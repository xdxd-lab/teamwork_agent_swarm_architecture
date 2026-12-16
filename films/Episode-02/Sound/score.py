"""Two lit windows. A commissioned, fully synthesized 146-second cue.
Beat and arrangement vary across the walk. No sample libraries or MIDI files.
"""
from instruments import Orchestra, R
import numpy as np

DURATION=146.
# Each voicing contains the bass, alternating bass and four upper voices.
H={
    'D':(38,45,54,57,61,64),  # Dmaj9
    'd':(38,45,54,57,62,64),  # Dadd9
    '6':(38,45,54,59,64,69),  # D6/9
    'G':(31,38,50,57,59,66),  # Gmaj9
    'g':(31,38,50,55,59,64),  # G6
    'A':(33,40,52,57,62,64),  # Asus
    'a':(33,40,52,55,61,64),  # A7
    'F':(42,37,52,57,61,66),  # F#m7
    'f':(42,37,52,57,62,69),  # D/F#
    'B':(35,42,54,57,62,64),  # Bm11
    'b':(35,42,50,57,61,66),  # Bm9
    'E':(40,35,55,59,62,66),  # Em9
    'C':(37,40,52,57,59,64),  # Aadd9/C#
    'X':(34,41,53,57,62,65),  # Bbmaj7
    'h':(37,44,53,56,59,64),  # C#7#9
    's':(33,40,52,57,59,64),  # Aadd9 no third
    'w':(31,38,50,55,58,64),  # Gm6
}

def paint():
    m=Orchestra(DURATION,46217)
    def section(a,b,changes,pulses,weight,pattern=0,colour=1.):
        assert len(changes)==len(pulses)==len(weight)
        beat=(b-a)/(4*len(changes))
        for j,(name,beatweight,dyn) in enumerate(zip(changes,pulses,weight)):
            if name=='-': continue
            c=H[name]
            m.bar(a+4*j*beat,beat,c,dyn/10,beatweight/10,(pattern+j)%4,
                  colour if beatweight else 0.)
    def reply(at,notes,vol=.9,side=-.20):
        m.answer(at,notes,vol,side)
    # The first three attacks are work already done. The fourth hangs on the ninth.
    question=[(0,66,1.0,1.72),(.33,69,.77,1.27),(.81,73,.71,1.46),(1.42,76,.86,1.82)]
    two_windows=[(0,71,.88,1.37),(.565,69,1.0,1.57)]
    # Entrance through a dissolving photo. Keep the first camera click exposed.
    section(.31,14.30,'DBGAfEA',[0,0,0,4,6,7,6],[5,6,7,7,8,8,9],0,.66)
    reply(.49,question,1.09,-.28)
    reply(4.13,two_windows,.76,.31)
    reply(6.42,[(0,64,.8,1.1),(.34,69,.92,1.42),(.65,71,.68,1.5)],.68)
    reply(10.46,[(0,67,.83,1.1),(.49,71,.70,.96),(.76,74,.75,1.22)],.82,-.29)
    reply(12.63,[(0,76,.82,1.13),(.61,74,.88,1.4)],1.03,.19)
    # A steady side-track. The two players exchange fragments on opposite sides.
    section(14.30,32.65,'DCBAGfEAs',[8,8,5,5,6,7,5,7,8],[8,8,7,7,8,8,7,8,8],2,.71)
    for at,ns,side in [(15.2,[66,69],-.37),(18.88,[66,64,62],.32),
                       (22.73,[67,71,74],-.31),(24.92,[69,66],.28),
                       (27.64,[64,66,71],-.38),(30.52,[76,71,69],.23)]:
        reply(at,[(d,n,.86**i,1.34) for i,(d,n) in enumerate(zip((0.,.43,.73),ns))],.73,side)
    # One shared motive, three iterations. The final pair of ostinati are independent.
    section(32.65,36.90,'GB',[7,6],[8,7],3,.62)
    section(36.90,44.20,'BbEs',[6,5,5,0],[8,8,7,6],1,.69)
    section(44.20,52.25,'GfEa',[7,7,7,5],[8,8,8,7],0,.89)
    section(52.25,60.10,'DGfA',[8,9,8,9],[9,9,8,9],2,.92)
    for step,(arrival,notes) in enumerate([(36.90,[62,66,71]),(44.20,[62,67,71,74]),
               (52.25,[62,66,69,73,76]),(55.61,[71,74,78])]):
        for i,note in enumerate(notes):
            m.mallet(arrival+.28+i*(.222-.018*step),note,.0185*(.91**i),-.45+i*.205,1.21,.55)
    reply(42.12,[(0,64,1.,1.14),(.32,66,.8,.94),(.86,64,.85,1.14)],.63,.31)
    reply(49.00,[(0,67,.77,1.2),(.31,66,.76,1.0),(.87,64,.94,1.1)],.72,-.28)
    # A small breath as the amber runner jumps in. The answer grows into a canon.
    section(60.10,66.55,'dGE',[7,9,8],[8,9,8],2,.97)
    for delay,transpose,p in [(0,0,-.56),(.57,12,.56)]:
        for j,note in enumerate((62,66,69,71,67,62,71)):
            m.harp(61.49+delay+.246*j,note+transpose,.023*(1 if not delay else .65),p,.88)
    section(66.55,70.40,'bA',[4,0],[7,6],1,.32)
    reply(66.77,[(0,66,.87,1.1),(.52,62,.85,1.0),(1.02,61,.62,1.0)],.71,.32)
    # PM's thought experiment. Staccato pizzicati clamber up a chromatic ladder;
    # after the last folder lands the music hangs, leaving room for the falling card.
    section(70.4,76.4,'BEX',[0,0,0],[8,8,8],2,.2)
    ladder=[(0.,47),(.371,54),(.6,59),(.867,62),(1.359,66),(1.61,64),
            (1.88,59),(2.125,64),(2.322,67),(2.847,71),(3.12,67),
            (3.45,71),(3.69,74),(4.035,65),(4.223,69),(4.42,74),
            (4.626,77),(4.82,74),(5.,69),(5.21,74),(5.445,77),(5.625,81),(5.821,82)]
    for j,(offset,note) in enumerate(ladder):
        side=.44 if j%2 else -.44
        m.mallet(70.4+offset,note,.027+(j/len(ladder))*.008,side,.43,.23)
        m.harp(70.4+offset+.011,note-12,.032,-side,.39)
    for j,note in enumerate([35,35,40,40,34,34]):
        m.low(70.4+j,note,.053,.48)
        m.low(70.4+j+.538,note+12,.033,.25)
    # A sustained, rounded question, then a deliberately suspended response.
    for i,n in enumerate([50,55,58,64]):
        m.veil(76.36+.018*i,n,.0076,[-.32,.28,-.51,.52][i],3.23)
    m.low(76.38,31,.038,2.2)
    reply(77.20,[(0,74,.75,1.28),(.41,70,.64,1.04),(.84,67,.65,1.2)],.81,.36)
    m.clip(79.42,80.28,.37,.22)
    # The little gold tab comes back. Restore D major and a less crowded score.
    section(80.35,92.,'d6GfEA',[0,0,5,5,6,4],[8,7,8,8,8,7],1,.44)
    reply(81.23,[(0,66,.88,1.34),(.31,69,.86,1.42),(.67,74,.98,1.75)],.97,-.31)
    reply(86.82,[(0,69,.78,1.52),(.64,66,.85,1.45)],.66,.25)
    reply(90.75,[(0,64,.81,1.1),(.52,62,.78,1.31)],.74,-.29)
    # Poll. The same lingering, unfinished chord returns per trigger; do not
    # introduce a separate rhythmic clock competing with the timer in the foley.
    section(92.,94.55,'s',[0],[6])
    for j,at in enumerate([94.55,97.60,100.50,103.20]):
        m.low(at,35,.021,1.43)
        for i,note in enumerate([54,57,61,64]):
            m.veil(at+.012*i,note,.005,(-.55,.4,-.44,.6)[i],1.70)
            m.harp(at+.17*i+.15,note,.014,-.37+.22*i,.73)
    # Sound design holds only the fan bed here. Restart in a different register.
    section(108.02,112.25,'GE',[0,0],[5,6],0,0)
    for j,n in enumerate([55,59,62,66,71]):
        m.harp(108.17+j*.377,n,.019, .31-.14*j,1.9)
    # The two callbacks supply the missing voicing before the join.
    m.low(112.09,33,.021,2.65)
    for i,note in enumerate([52,57,62]):
        m.veil(112.11+.13*i,note,.0063,(-.55,.4,-.44)[i],3.38)
    section(115.35,127.40,'DGBfEA',[6,7,8,7,5,5],[9,8,8,8,7,7],1,.74)
    reply(115.38,[(0,74,1.,1.74),(.31,69,.8,1.1),(.59,66,.8,.92)],1.04,.22)
    reply(119.68,[(0,62,.87,1.6),(.42,66,.82,1.2),(.79,71,.71,1.6)],.54,.29)
    reply(124.94,[(0,64,.82,1.4),(.55,66,.69,1.1)],.76,-.33)
    # The two silent assistants have an exit melody on opposite sides.
    section(127.4,131.15,'dG',[6,4],[8,8],3,.85)
    reply(127.72,[(0,74,.84,1.4),(.32,69,.82,1.2),(.60,66,.70,1.3)],1.05,-.52)
    reply(128.98,[(0,79,.73,1.3),(.31,74,.79,1.42),(.69,71,.76,1.4)],.93,.51)
    section(131.15,135.65,'BA',[0,0],[6,6],0,.41)
    reply(131.54,two_windows,.73,.33)
    section(135.65,141.25,'fGA',[0,0,0],[7,7,8])
    reply(136.03,[(0,66,.80,1.5),(.53,69,.78,1.2)],.67,-.31)
    reply(138.65,[(0,71,.84,1.27),(.39,74,.72,.87),(.78,76,.78,.92)],.79,.30)
    # Title. The quartet from frame one finally lands on the tonic.
    section(141.25,145.48,'D6',[0,0],[10,10],0,0)
    reply(141.28,question,1.21,-.35)
    reply(143.33,[(0,74,1.,2.36),(.42,69,.80,1.85),(.81,62,.75,1.57)],1.23,.31)
    for j,n in enumerate([50,54,59,62,64,69,74]):
        m.harp(143.35+.068*j,n,.023,-.62+.196*j,1.77)
    m.diffuse(1.17,.028,4.54,[(.043,.065),(.077,.073),(.213,.054),(.376,.077)],4700,.149)
    m.clip(105.76,107.989,.264,.23)
    # Reserve acoustic space for the single uninterrupted handoff.
    m.clip(119.14,120.36,.193,.41,.78)
    m.ramp(0.,.115,0.,1.)
    m.ramp(145.02,DURATION,1.,0.)
    m.cut_low(31)
    return m.out
