"""Episode 02. Add joint-level acting on top of an existing rig.pose().

All effectors are actor-local. A positive side is the viewer's right in the
front view. The director owns the blend envelope w and the scene clock t.
No internal state is kept, so different shots can render in any order.
"""
from math import pi, sin, cos, exp
import numpy as np
from scipy.spatial.transform import Rotation
from rig import _rx, _ry, _rz, _xf, _ik, _sub, ARM, FORE, TIP

KINDS = ('think', 'fold', 'listen', 'adjust', 'thumb', 'offer', 'wave', 'catch', 'point')


def _between(a, b, f):
    if f >= 1.:
        return b
    if f <= 0.:
        return a
    v = Rotation.from_matrix(a.T @ b).as_rotvec()
    return a @ Rotation.from_rotvec(f*v).as_matrix()


def _incline(head, pitch, roll):
    # Keep the neck mounting centred while the screen pitches or tilts.
    r = head[:3,:3] @ _rz(roll) @ _rx(pitch)
    return _xf(head[:3,3]+(r-head[:3,:3])[:,1]*.249, r)


def _hand(m, kind, s, upper, w, t):
    key = '+' if s > 0 else '-'
    body, head = m['chest'], m['head']
    base = body[:3,:3]
    shoulder = m['arm'+key][:3,3]
    old = m['palm'+key]
    offset = old[:3,3]-shoulder
    # Angle conventions follow the rig. Local -Y extends the fingers, local
    # +Z carries the armoured back of the hand, and the finger hinges curl
    # into -Z. Each role has its own phase within the gesture.
    beat = sin(3.36*t+.43*s)
    bob = sin(4.69*t+.28*s)
    arc = (.083,.159)
    pole = (.76,-1.04,-.56)
    fan = (.027,-.026)
    if kind == 'fold':
        # Cross the wrists at two heights so the cuff shells pass each other.
        p = (.085 if upper else .155, .012 if upper else -.286,
             .585 if upper else .578)
        pole = (.94,-.42 if upper else -.98,1.37)
        arc = (.117,.208 if upper else .115)
        yaw,roll,pitch = -.06, -1.695 if upper else -1.636, .04
        curl = (.19,.29,.45,-.57)
    elif kind == 'think':
        pole = (.83,-1.06,.41)
        arc = (.119,.243)
        yaw,roll,pitch = -.067, pi+.472, .172
        curl = (.056,1.34,.18,-.84)
    elif kind == 'listen':
        # The wrist lands just below the ear cushion. An extended forefinger
        # makes contact on the underside while the other fingers remain bent.
        pole = (1.08,-1.25,-.49)
        arc = (.155,.201)
        yaw,roll,pitch = -.097, pi-.004, .037
        curl = (.041,1.17,.18,-.79)
    elif kind == 'adjust':
        pole = (.39,-1.23,.01)
        arc = (.095,.228)
        yaw,roll,pitch = -.14, pi+.122, -.019
        curl = (.018,.219,.13,-.68)
    elif kind == 'thumb':
        p = (.896,.071+.023*bob,.576)
        pole = (.66,-1.24,-.40)
        yaw,roll,pitch = 1.105, -pi/2-.06+.058*beat, -.025
        curl = (1.55,1.54,-.061,-1.578)
    elif kind == 'wave':
        # The forearm leads the wrist. The rebound phase lags at the fingers.
        cycle = 8.86*t+.45*s
        p = (1.144+.032*cos(cycle),.214+.033*sin(cycle),.184)
        pole = (.86,-.90,-.66)
        arc = (.130,.160)
        yaw,roll,pitch = -.181, pi-.36+.432*sin(cycle-.66), -.17+.081*cos(cycle-.3)
        curl = (.147+.093*cos(cycle-1.4),.207+.118*cos(cycle-1.56),-.22,-.88)
        fan = (.129,-.117)
    elif kind == 'point':
        p = (.971,.045+.036*beat,.495)
        yaw,roll,pitch = -.63,1.798,-.091
        curl = (.012,1.53,-.101,-.71)
    else:  # 'offer' or 'catch'
        active = kind == 'catch'
        p = (.834 if active else .902, -.065+.035*bob, .656 if active else .529)
        pole = (.78,-1.04,-.70)
        yaw,roll,pitch = (-2.61 if active else -2.27), .024, pi/2+.081+.045*beat
        curl = (.194 if active else .055, .24 if active else .116, -.22, -.85)
        fan = (.066,-.063)
    # Pin only the index contact to the moving head. The palm and other
    # fingers retain their own orientations so no finger passes through it.
    def palm_at(v):
        return _ry(s*(-.091+(yaw+.091)*v)) @ _rz(s*(.059+(roll-.059)*v)) @ _rx(-.219+(pitch+.219)*v)
    finger = ('index','digits','thumb')
    final = (_rz(s*fan[0]) @ _rx(curl[0]), _rz(s*fan[1]) @ _rx(curl[1]),
             _rz(s*curl[3]) @ _rx(curl[2]))
    if kind in ('listen','adjust','think'):
        if kind == 'listen':
            anchor = (1.020*s, -.288-.006*(1.-bob), .125)
        elif kind == 'adjust':
            anchor = (.482*s, -.172+.015*bob, .802)
        else:
            anchor = (.089*s, -.610, .513)
        tip = np.array((s*.078,-.146,.011)) + final[0] @ (0.,-TIP,0.)
        goal = _sub(head,anchor) - shoulder - base @ palm_at(1.) @ tip
    else:
        goal = base @ np.array([s*(p[0]-.474),p[1],p[2]])
    # A smooth spatial lead around the chest, without scaling either link.
    lift = sin(pi*w)
    travel = offset*(1.-w) + goal*w + base @ (s*arc[0]*lift,0.,arc[1]*lift)
    # Soften the elbow stop before full extension. The blend vanishes at
    # the start of a transition, retaining the incoming hand placement.
    room = .043*lift+.011*w
    threshold = ARM+FORE-.0001-room
    length = np.linalg.norm(travel)
    if length > threshold:
        travel *= (threshold+room*(1.-exp((threshold-length)/room)))/length
    wrist = shoulder + travel
    # Preserve the incoming hinge plane even while lowering a pointing arm.
    axis = offset/np.linalg.norm(offset)
    bend = m['fore'+key][:3,3]-shoulder
    bend = bend-axis*(bend@axis)
    prior = np.array((s*.58,-.68,-1.))
    axial = axis*(prior@axis)
    pole_before = axial + bend*(np.linalg.norm(prior-axial)/max(1e-8,np.linalg.norm(bend)))
    pole_after = base @ (s*pole[0],pole[1],pole[2])
    pole_dir = pole_before*(1.-w) + pole_after*w
    arm,fore,pos = _ik(shoulder,wrist,pole_dir,ARM,FORE,True)
    m['arm'+key],m['fore'+key] = arm,fore
    # Follow a directed arc instead of taking the shortest quaternion path
    # across a 180-degree palm turn. This avoids mid-wave flips.
    lag = w*(.72+.28*w)
    rot = _between(old[:3,:3] @ palm_at(0.).T, base, lag) @ palm_at(lag)
    palm = m['palm'+key] = _xf(pos,rot)
    for name, end in zip(finger,final):
        prev = m[name+key]
        anchor = old[:3,:3].T @ (prev[:3,3]-old[:3,3])
        local = old[:3,:3].T @ prev[:3,:3]
        m[name+key] = _xf(_sub(palm,anchor), rot @ _between(local,end,lag))


def apply_gesture(mats, k, kind, w, t, side=1):
    """Return a new pose with the requested hand(s) posed; no input mutations.

    Use side=-1 for DEV thinking, side=+1 for the Analyst's focus barrel.
    'fold' uses both hands: side selects the upper forearm. For close-ups,
    head contact works best with modest head yaw. 'catch' cups the palm and
    extends it forward. 'point' is useful for poking the floating whiteboard.
    """
    if not kind or w <= 0:
        return mats
    if kind not in KINDS:
        raise ValueError(f'Unknown gesture: {kind}')
    w = min(1.,float(w))
    s = 1 if side>=0 else -1
    m = mats.copy()
    if kind in ('think','listen','adjust','thumb','wave'):
        pitch,roll = {'think':(.044,-.080*s), 'listen':(.012,-.065*s),
                      'adjust':(.147,-.128*s), 'thumb':(-.039,.049*s),
                      'wave':(-.024,.071*s)}[kind]
        m['head'] = _incline(m['head'], w*(pitch+.008*sin(4.1*t+k)), w*roll)
        if kind=='adjust':
            h=m['head']
            h[:3,:3] = _ry(s*w*max(.0, .198-.9*s*h[0,2])) @ h[:3,:3]
    _hand(m,kind,s,True,w,t)
    if kind=='fold':
        _hand(m,kind,-s,False,w,t)
    return m
