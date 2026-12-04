"""Doctor's room: exam table, cabinets + sink, eye chart, stool, jar of lollipops. Kid on the table, parent beside. -- night"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_common import *
import people as PP, pose as PO, mats as MT, geo as G, props2 as P2, motions as MO
import tex2 as TX
from palette import CLOTH, HAIR, SKIN
start('doctor'); R = G.root('doctor_room'); WY = 1.3
P2.room_shell2(R, TX.plaster('#cfe0d8', amount=0.06), P2._checker('#efe9de', '#d9d0c0', 0.3), WY, left_x=-1.8, height=2.7, wainscot='#5fa8a0')
P2.exam_table2('table', (-0.35, WY - 0.45, 0), 0, None)
P2.counter2('cabinets', (1.25, WY - 0.31, 0), 0, None, w=1.0, colour='#efe6d2', top='#e9e6e0', sink=True)
P2.upper_cab2('upper', (1.25, WY, 1.5), 0, None, w=1.0, colour='#efe6d2')
P2.eye_chart2(R, -1.2, 1.55, WY)
P2.window2(R, 0.45, 1.75, WY, w=0.6, h=0.7, night=night, panes=(2, 2))
P2.doctor_stool2('stool', (0.65, -0.1, 0), 0, None)
G.cyl(R, 'lolly_jar', 0.08, 0.2, MT.glass(), (0.95, WY - 0.3, 0.94), seg=20)
for i in range(6):
    a = i * 1.05
    G.ball(R, 'lolly', 0.03, MT.matte(('#e8475f', '#f2c94c', '#5fb0e8')[i % 3], 0.4), (0.95 + 0.04 * math.cos(a), WY - 0.3 + 0.04 * math.sin(a), 1.2 + 0.03 * (i % 2)), seg=10, rings=6)
    G.rod(R, (0.95 + 0.03 * math.cos(a), WY - 0.3 + 0.03 * math.sin(a), 1.0), (0.95 + 0.04 * math.cos(a), WY - 0.3 + 0.04 * math.sin(a), 1.18), 0.003, MT.matte('#f8f4ec', 0.8), 'stick', seg=5)
kid = PP.build_person('kid', 'kid', 'bob', 'dress', skin=SKIN['fair'], colors=dict(top='#7fa6d6', shoes='kid', shoe='#c4532f'), hair_col=HAIR['blonde'], expr='worried', loc=(-0.2, WY - 0.75, 0))
PO.relax(kid); MO.sit_chair(kid, 1, (-0.2, WY - 0.72, 0.81), yaw=0, dur=1)
mom = PP.build_person('mom', 'woman', 'bob', 'cardigan', skin=SKIN['fair'], colors=dict(top='#c4532f', bottom=CLOTH['denim'], shoes='sneaker'), hair_col=HAIR['blonde'], expr='soft', loc=(-1.05, -0.2, 0))
mom.arm.rotation_euler.z = math.radians(-50); PO.relax(mom); MO.hand_on_shoulder(mom, kid, 1, side='r', hold=2)
bpy.context.scene.frame_set(3)
lights(day_fill=70, night_fill=20)
shoot('doctor', (0.3, -3.0, 1.45), (-0.55, 0.35, 0.95))
