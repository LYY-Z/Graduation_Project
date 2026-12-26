# -*- coding: utf-8 -*-
"""答辩 PPT 第 8 版第 9 页的两段三联视频：画面与 prep_media_v7_b.py 相同，只裁掉开头 42 帧（1.4 s），两段同样处理，保持同步。
源片第 60 帧（回合第 5.0 s）起失效，裁后失效出现在第 0.6 s。输出 figs/v8/b_k3.mp4、b_k4.mp4（1920x480，30 帧/秒，12.6 s，无音轨）与封面帧。
用法：D:/sortware/Python/Install/python.exe prep_media_v8.py <临时目录>"""
import io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CUT = 42
code = io.open(os.path.join(HERE, "prep_media_v7_b.py"), encoding="utf-8").read()
code = code.replace('OUT = M.HERE + "/v7/"', 'OUT = M.HERE + "/v8/"; M.IDX = M.IDX[%d:]' % CUT); assert "/v8/" in code
exec(compile(code, "prep_media_v7_b.py", "exec"))
