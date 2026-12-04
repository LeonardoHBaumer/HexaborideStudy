
import numpy as np, pandas as pd, pycatima as pc
NA=6.02214e23; U=1.66053907
AM={'Ca':40.078,'Sr':87.62,'Ba':137.327}; MBN=10.811; MB10=10.013; ML=6.941
F10={'nat':0.199,'B10':1.0}
SIG10=3.86712e-21   # cm2 = 3867.12 b: ENDF/B-VIII.0 (Carlson 2018) 3844.121 b x sqrt(25.3/25)
SIG6=940e-24
XLI={0:0.0,1:0.07071,25:0.17949}
RHO_NEW={'Ca':2.4311,'Sr':3.4104,'Ba':4.3186}
MALI={1:0.491,25:1.245}
Egrid=np.arange(0.005,2.0001,0.005)
_el={'Ca':pc.Material(40.078,20,1.55),'Sr':pc.Material(87.62,38,2.6),'Ba':pc.Material(137.327,56,3.5),
     'B':pc.Material(10.811,5,2.34),'Li':pc.Material(6.941,3,0.534),'Al':pc.Material(26.98,13,2.70),'Si':pc.Material(28.0855,14,2.33)}
_S={}
def S_el(sp,el):
    if (sp,el) not in _S:
        Ap,Zp=(4,2) if sp=='alpha' else (7,3)
        _S[(sp,el)]=np.array([pc.dedx(pc.Projectile(Ap,Zp,Zp,E/Ap),_el[el]) for E in Egrid])   # MeV cm2/g?
    return _S[(sp,el)]
def parse(mat):
    cat=mat[:2]; enr='B10' if '_B10' in mat else 'nat'
    li=0 if 'Li' not in mat else (25 if 'Li25' in mat else 1)
    return cat,enr,li
def comp(mat,rho_base=None):
    cat,enr,li=parse(mat); rb=(rho_base or RHO_NEW)[cat]
    MB=MBN if enr=='nat' else MB10
    M0=AM[cat]+6*MBN; x=XLI[li]; M=AM[cat]+6*MB+x*ML
    rho=rb*(AM[cat]+6*MB)/M0   # rule B (2026-12-04): density of the undoped compound with the same B isotopic composition
    w={cat:AM[cat]/M,'B':6*MB/M}
    if li: w['Li']=x*ML/M
    n10=6*F10[enr]*rho*NA/M; n6=x*0.075*rho*NA/M
    return dict(cat=cat,enr=enr,li=li,M=M,rho=rho,w=w,n10=n10,n6=n6,bscale=(MBN/MB10 if enr=='B10' else 1.0))
class Stack:
    """Range table R(E) [um] and inverse for one species in a medium given mass fractions w (dict el->w) and density rho.
    S_el is per gram for the natural element; boron enriched in 10B has the same stopping per atom, so per gram it is scaled by M(nat)/M(B-10)."""
    def __init__(s,sp,w,rho,bscale=1.0):
        S=sum(w[e]*S_el(sp,e)*(bscale if e=='B' else 1.0) for e in w)          # MeV cm2/g
        inv=1/S
        R=np.concatenate([[2*Egrid[0]*inv[0]],2*Egrid[0]*inv[0]+np.cumsum(0.5*(inv[1:]+inv[:-1])*np.diff(Egrid))])
        s.E=np.concatenate([[0.0],Egrid]); s.R=np.concatenate([[0.0],R])/rho*1e4   # um
    def range(s,E): return float(np.interp(E,s.E,s.R))
    def E_after(s,E0,path):
        R0=np.interp(E0,s.E,s.R); r=R0-path
        return np.where(r>0,np.interp(np.maximum(r,0),s.R,s.E),0.0)
PROD=[('alpha',1.4721,0.937),('Li7',0.8398,0.937),('alpha',1.7766,0.063),('Li7',1.0150,0.063)]
def sig_tot(c): return c['n10']*SIG10+c['n6']*SIG6
def readout_model(mat,t,rho_base=None):
    c=comp(mat,rho_base); S=c['n10']*SIG10*1e-4   # products modelled: B-10(n,alpha) only  # 1/um
    tabs={sp:Stack(sp,c['w'],c['rho'],c['bscale']) for sp in('alpha','Li7')}
    x=np.linspace(0,t,4001); d=t-x; dens=S*np.exp(-S*x)
    tot=0.0
    for sp,E,F in PROD:
        R=tabs[sp].range(E); f=np.where(d<R,0.5*(1-d/R),0.0); tot+=F*np.trapezoid(dens*f,x)
    return tot
_AL=Stack('alpha',{'Al':1.0},2.70); 
def pin_model(mat,t,theta_keV,rho_base=None,tAl=0.05,tSi=0.10,ion_only=True):
    """Ion-triggered probability per incident neutron: product going forward crosses film (path d/cos), Al tAl, p++Si tSi (um)
       and deposits E_left in active Si; trigger if E_left>theta."""
    c=comp(mat,rho_base); S=c['n10']*SIG10*1e-4   # products modelled: B-10(n,alpha) only
    tabs={sp:Stack(sp,c['w'],c['rho'],c['bscale']) for sp in('alpha','Li7')}
    tAlS={sp:Stack(sp,{'Al':1.0},2.70) for sp in('alpha','Li7')}; tSiS={sp:Stack(sp,{'Si':1.0},2.33) for sp in('alpha','Li7')}
    x=np.linspace(0,t,801); d=t-x; dens=S*np.exp(-S*x)
    mu=np.linspace(1e-3,1,400)   # cos(theta) forward hemisphere, uniform in cos -> isotropic
    tot=0.0
    for sp,E,F in PROD:
        E1=tabs[sp].E_after(E,d[:,None]/mu[None,:])          # after film
        E2=tAlS[sp].E_after(E1,tAl/mu[None,:]) if True else E1  # note E_after takes initial E arrays via interp
        E3=tSiS[sp].E_after(E2,tSi/mu[None,:])
        trig=(E3*1e3>theta_keV).astype(float)
        p=np.trapezoid(trig,mu,axis=1)*0.5               # forward half-space: 0.5 * mean over mu
        tot+=F*np.trapezoid(dens*p,x)
    return tot
