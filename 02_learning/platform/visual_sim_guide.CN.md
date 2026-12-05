# 看仿真、手动加扰动：可视化仿真上手指南

更新：2026-12-05。适合没有仿真经验的同学。目标：亲眼看到 Go2-W 轮足机器狗在仿真里怎么走，自己动手"弄坏"它（关掉电机、加负载、推它、把它翻倒），看策略怎么应对。

> **安全约定**：本文不写服务器地址和密码。地址和端口抄 [vnc.md](vnc.md) 第 1 步那条命令；密码每次自己输入。服务器多人共用，只停自己启动的程序。

---

## 0. 三种看法，先选一种

| 方式 | 要做什么 | 能不能操作 | 推荐度 |
|---|---|---|---|
| A. 看录好的视频 | 双击 mp4 | 不能 | 第一步先看这个 |
| B. 浏览器实时画面 | 开 SSH 隧道 + 一条命令 + 打开网页 | 能，网页上有按钮和命令框 | **推荐**，已完整验证 |
| C. 服务器桌面里的 Isaac Sim 窗口 | 按 vnc.md 打开远程桌面 + 在桌面终端里一条命令 | 能，终端里打字或窗口里按键 | 能用（已验证窗口能显示、能下命令），但只有真实速度的一半左右 |

本地电脑**不需要**装 Isaac Sim；所有计算都在服务器上。

---

## 1. 看录好的视频

视频在自己电脑的 `D:\LYY\Graduation_Project_videos\2026-12-05\`（不在 git 仓库里）。同一文件夹里的 `index.md` 列出每个视频对应的模型、场景和要看什么。双击 mp4 即可播放（Windows 自带的"媒体播放器"或"电影和电视"都行）。

文件名格式：`<模型>_<场景>_<模式>.mp4`，例如 `fault_dead_calf_gram.mp4` = 故障训练模型、左前膝电机失效、部署模式。

画面上各部分的意思：

| 位置 | 内容 |
|---|---|
| 左上角文字 | 模型名、模式、场景名；`t` = 仿真时间；`cmd` = 给机器狗的速度指令；`actual` = 它实际的速度；`score(3s)` = 最近 3 秒跟踪得分（1 = 完全按指令走，0 = 完全没跟上）；`alpha` = GRAM 对自己工况估计的信心；`falls` = 摔倒次数 |
| 右下角 4×4 方格 | 16 个电机的状态。行：FL 左前、FR 右前、RL 左后、RR 右后；列：hip 髋、thigh 大腿、calf 膝（小腿）、wheel 轮子。**绿**正常，**红**失效，**橙**变弱，**蓝**卡死 |
| 画面中间红条 | 刚发生的事件，例如 `t=6.0s: kill FL_calf` 表示第 6 秒左前膝电机失效 |
| 机器狗上方箭头 | **绿箭头** = 指令速度方向，**蓝箭头** = 实际速度方向。两者重合说明跟得好 |

三个模型：

| 简称 | 训练方式 |
|---|---|
| `nofault` | GRAM，训练时**没有**电机故障 |
| `fault` | GRAM，训练时随机让 1 个电机力矩为零（论文的主模型） |
| `wfam` | 在 `fault` 基础上，用更多种故障（卡死、变弱、多电机等）继续训练 |

---

## 2. 实时仿真

### 2.1 第一次准备：给服务器起个短名字（只做一次）

在自己电脑按 `Win` 键，输入 `PowerShell`，回车。复制运行：

```powershell
mkdir $HOME\.ssh -Force; notepad $HOME\.ssh\config
```

记事本问"是否创建新文件"，点"是"。粘贴下面 5 行，把 `<地址>`、`<端口>`、`<用户名>` 换成 [vnc.md](vnc.md) 第 1 步命令里的值（`-p` 后面是端口，`@` 前面是用户名，`@` 后面是地址），保存，关闭记事本：

```
Host lyy
    HostName <地址>
    Port <端口>
    User <用户名>
    ServerAliveInterval 30
```

以后 `ssh lyy` 就等于完整的登录命令。测试：

```powershell
ssh lyy
```

输入密码（屏幕上不显示，正常），看到 `...@RTXPro5000x2:~$` 就成功了。输入 `exit` 退出。

### 2.2 方式 B：浏览器实时画面（推荐）

**第 1 步：开窗口 1，带隧道登录。** PowerShell 里运行：

```powershell
ssh -L 8765:127.0.0.1:8765 lyy
```

- `-L 8765:127.0.0.1:8765`：把服务器上的 8765 端口"搬"到自己电脑的 8765 端口，浏览器才能看到画面。

输入密码。**这个窗口一直开着。**

**第 2 步：在窗口 1 里启动仿真。**

```bash
bash /data3/robotic_dog/lyy_ws/gram_innov/scripts/w/play.sh fault web 1
```

| 参数 | 意思 | 可选值 |
|---|---|---|
| 第 1 个 `fault` | 用哪个模型 | `nofault`、`fault`、`wfam`，或完整的训练文件夹名 |
| 第 2 个 `web` | 看法 | `web`（浏览器）或 `gui`（远程桌面窗口） |
| 第 3 个 `1` | 几只机器狗 | 1～4（多只时命令默认对所有狗生效） |
| 第 4 个（可省略） | 模式 | `gram`（默认，部署时的样子）、`zero`、`full`，见第 3 节 |
| 第 5 个（可省略） | 端口 | 默认 `8765`；被占用时换 `8766` 等，隧道命令里的两个数字也要一起换 |

你应该看到 `[play.sh] web page: ...`，然后约 1 分钟后出现：

```
[PLAY] READY. Type commands here, in the web page, or with wctl.sh (help = list).
```

**第 3 步：打开网页。** 在自己电脑的浏览器打开 <http://127.0.0.1:8765>。

你应该看到：左边是跟着机器狗的实时画面（和录好的视频同样的文字和方格），右边是命令框、一排常用按钮和当前状态。机器狗原地站着。

**第 4 步：下命令。** 三个地方都可以：

1. 网页按钮（最省事）；
2. 网页命令框里打字，回车发送，例如 `cmd 1 0 0`；
3. 窗口 1 里直接打字回车（仿真的输出会夹在中间，不影响）。

试一下：点 `forward 1`，机器狗应该往前开，绿箭头和蓝箭头指向前方；再点 `kill FL_calf`，画面中间出现红条，右下角左前 calf 变红；看左前腿和车身高度有什么变化。

**画面速度**：状态里 `speed 0.8x real time` 表示仿真比真实时间慢一点（服务器上别人也在跑任务）。网页画面大约每秒 8～12 帧，略卡是正常的。

### 2.3 方式 C：远程桌面里的 Isaac Sim 窗口

1. 按 [vnc.md](vnc.md) 第 1～3 步打开服务器桌面（浏览器里看到 Ubuntu 桌面）。
2. 在服务器桌面里打开终端：点左上角 `Activities`，输入 `Terminal`，回车。
3. 在这个终端里运行：

   ```bash
   bash /data3/robotic_dog/lyy_ws/gram_innov/scripts/w/play.sh fault gui 2
   ```

4. 约 1～2 分钟后弹出 Isaac Sim 窗口，3D 视图里有 2 只机器狗，还有一个 `W-Play status` 小窗口显示状态。终端里出现 `READY`。
5. 下命令：
   - 点一下**服务器桌面里的终端**，在里面打字回车（最可靠）；
   - 或者再开一个 PowerShell 窗口，`ssh lyy` 登录后运行 `bash /data3/robotic_dog/lyy_ws/gram_innov/scripts/w/wctl.sh`，在 `w>` 提示符后打字；
   - 或者点一下 Isaac Sim 的 3D 视图，用键盘：方向键 ↑↓ 前后加减速、←→ 左右平移、`Z`/`X` 左右转、`S` 停、`K` 随机关一个电机、`H` 全部修好、`R` 复位、`F` 翻倒、`P` 从右边推、`O` 从左边用力推、`M` 切换模式、`N` 开关"摔倒不复位"、`1`～`4` 镜头跟第几只狗。

注意：

- **不要**点 Isaac Sim 自己的播放/停止按钮，也不要按空格键（会暂停时间轴，仿真会出错）。
- 远程桌面画面比方式 B 慢，大约是真实速度的 0.5 倍（动作像慢放）。只想看和操作，用方式 B 更顺。
- 窗口只能用 0 号显卡显示，`play.sh` 会自动选 0 号，不要自己设 `GPU=1`。
- 键盘控制还没有人实际按过测试；如果按键没反应，用终端或 `wctl.sh`。

---

## 3. 命令一览

电机名字：腿 `FL` 左前、`FR` 右前、`RL` 左后、`RR` 右后；关节 `hip` 髋（腿左右摆）、`thigh` 大腿（腿前后摆）、`calf` 膝/小腿（腿伸缩）、`wheel` 轮子。写成 `FL_calf` 这样。也可以写整条腿 `FL`（4 个电机），或一类关节 `calf`（4 条腿的膝）。

方向：`x` 向前，`y` 向左（负数向右），转向正数是逆时针（向左转）。

| 命令 | 作用 | 例子 |
|---|---|---|
| `cmd VX VY WZ` | 速度指令：前进 m/s、左移 m/s、转向 rad/s（训练范围都是 -1～1） | `cmd 1 0 0` 前进；`cmd 0 0.5 0` 向左平移；`cmd 0 0 1` 原地左转；`cmd 0 0 0` 停 |
| `kill 电机...` | 电机失效：力矩为零，关节随便晃 | `kill FL_calf`；`kill FL_calf FL_wheel`；`kill FL`（整条腿） |
| `weak 电机 S` | 电机变弱：力矩乘 S（0～1） | `weak FR_thigh 0.3` |
| `lock 电机...` | 卡死：关节固定在当前角度不动（像齿轮卡住） | `lock RR_calf` |
| `heal [电机]` | 修好；不写电机 = 全部修好 | `heal`；`heal FL_calf` |
| `killrand N` | 随机让 N 个电机失效 | `killrand 4` |
| `mass KG` | 背上加负载（公斤），0 = 去掉 | `mass 9` |
| `fric M` | 地面摩擦倍数，1 正常，0.1 像冰面 | `fric 0.1`；`fric 1` |
| `push 方向 N [秒]` | 推一下（默认 0.2 秒）。方向 `x -x y -y z -z`，相对机器狗自己的朝向 | `push y 150` 从右往左推；`push -y 300` 从左往右用力推 |
| `force FX FY FZ` | 持续的力（牛），`force 0 0 0` 撤掉 | `force 0 40 0` 一直往左推 |
| `flip [side/back]` | 把它翻倒（侧倒/仰面），同时自动打开 `nofall on` | `flip` |
| `nofall on/off` | on = 摔倒后**不**自动复位（为了看它能不能自己起来） | `nofall off` |
| `reset` | 扶起来重新站好（故障、负载、摩擦**保留**） | `reset` |
| `mode gram/zero/full` | 策略用哪种工况信息：`gram` 部署时的样子（从最近动作历史里估计）；`zero` 不用工况信息（"稳健"策略）；`full` 直接告诉它真实参数（作弊的上限） | `mode zero` |
| `follow K` | 镜头跟第 K 只狗（从 0 数） | `follow 1` |
| `view 名字` | 换镜头角度：`near`（默认斜侧）、`side`、`back`、`front`、`top`、`far` | `view side` |
| `rec start 名字` / `rec stop` | 把当前画面录成视频（方式 B 已验证；方式 C 还没测过） | `rec start mytest` |
| `status` | 打印当前状态 | |
| `help` | 打印全部命令 | |
| `quit` | 结束仿真 | |
| `@K 命令` | 只对第 K 只狗生效（默认对所有狗） | `@1 kill FL_calf` |

`status` 里几项的意思：`tracking score` 跟踪得分（1 最好）；`falls` 摔倒次数；`GRAM alpha` 1 表示 GRAM 相信自己估计出来的工况，越接近 0 越退回"稳健模式"；`uncertainty` 估计的不确定程度；`|est-true latent|` 估计的工况编码和真实工况编码差多远。

---

## 4. 十个实验：从轻到重

建议用方式 B，1 只狗，`fault` 模型。每做完一个，`heal`、`cmd 0 0 0`、`reset` 回到初始状态。

| # | 输入 | 看什么 |
|---|---|---|
| 1 | `cmd 1 0 0`，过几秒 `cmd 0 0.6 0`，再 `cmd 0 0 1` | 正常时怎么开：是靠轮子滚还是迈腿？横移和转向时腿怎么配合？绿蓝箭头应该重合，得分接近 1 |
| 2 | `cmd 0.8 0 0` 后 `kill FL_wheel` | 一个轮子没劲了：车身会不会往一侧偏？其他三个轮子怎么补偿？ |
| 3 | `heal`，再 `kill FL_calf` | 膝盖电机失效：左前腿怎么变？车身高度（status 里的 height）掉多少？还能不能走直线？ |
| 4 | `heal`，`kill FL_hip`，`cmd 0 0.5 0`（向左，也就是坏的那一侧） | 髋失效时往坏的一侧横移最难：得分掉多少？对比 `cmd 0 -0.5 0`（往右） |
| 5 | `heal`，`cmd 0.8 0 0`，然后 `lock FL_calf` | "卡死"和"失效"不同：腿被固定住，不能弯。对比第 3 个实验 |
| 6 | `heal`，`killrand 2`，再 `killrand 2`（共 4 个），再 `killrand 4` | 坏的电机越来越多，什么时候开始摔？右下角方格看坏了哪些 |
| 7 | `heal`，`mass 9`，`cmd 1 0 0`；然后 `mass 0`、`fric 0.1` | 背 9 kg 或在冰面上：会不会打滑、跟不上？看 `alpha` 有没有变 |
| 8 | `fric 1`，`cmd 0.8 0 0`，`push y 150`，再 `push -y 300` | 被推之后几秒内能不能回到直线？300 N 会不会推倒？ |
| 9 | `kill FL_calf`，然后依次 `mode gram`、`mode zero`、`mode full`，每种看 10 秒 | 三种工况信息下得分差多少？这正是论文要比较的东西 |
| 10 | `heal`，`flip` | 翻倒后能不能自己起来？（目前的模型没训练过翻身，通常起不来——这是一个能力空白。）看完 `reset` |

进阶：用 `nofault` 模型重复第 3、4、6 个实验，对比"训练时见过故障"和"没见过"的差别。

---

## 5. 录自己的视频

**办法一：实时仿真时边玩边录。** 命令框里输入 `rec start 我的名字`（只用英文、数字、下划线），做实验，然后 `rec stop`。视频存在服务器 `/data3/robotic_dog/lyy_ws/gram_innov/play/clips/我的名字.mp4`。

**办法二：写一个"剧本"，自动录（适合要反复比较的场景）。**

1. 登录服务器（`ssh lyy`），复制一份示例剧本：

   ```bash
   cp /data3/robotic_dog/lyy_ws/gram_innov/scripts/w/sc_play_starter.txt /data3/robotic_dog/lyy_ws/gram_innov/play/my_scen.txt
   nano /data3/robotic_dog/lyy_ws/gram_innov/play/my_scen.txt
   ```

   每行是一个视频：`名字 | 秒数 | 时间: 命令 ; 时间: 命令 ... | 说明`。例如：

   ```
   my_test | 15 | 0: cmd 1 0 0 ; 5: kill RR_thigh ; 10: push y 200 | 5 秒右后大腿坏，10 秒推一下
   ```

   `nano` 里 `Ctrl+O` 回车保存，`Ctrl+X` 退出。

2. 录制（约 1 分钟启动 + 每个视频约 20～60 秒）：

   ```bash
   bash /data3/robotic_dog/lyy_ws/gram_innov/scripts/w/record.sh fault /data3/robotic_dog/lyy_ws/gram_innov/play/my_scen.txt
   ```

   | 参数 | 意思 |
   |---|---|
   | `fault` | 模型（`nofault`/`fault`/`wfam`） |
   | 剧本文件 | 上一步那个 |
   | 第 3 个（可省略） | 模式 `gram`/`zero`/`full`，默认 `gram` |
   | 第 4 个（可省略） | 视频存放目录，默认 `play/videos/<月日>` |
   | 第 5 个（可省略） | 只录其中几行，名字用逗号隔开，例如 `my_test` |

   你应该看到每录完一个打印一行 `[PLAY] saved ...mp4 ... final score(3s)=... falls=...`，最后 `[record.sh] exit 0`。

**下载到自己电脑**（在自己电脑的 PowerShell 里运行，不是服务器里）：

```powershell
scp "lyy:/data3/robotic_dog/lyy_ws/gram_innov/play/clips/*.mp4" D:\LYY\Graduation_Project_videos\
scp -r "lyy:/data3/robotic_dog/lyy_ws/gram_innov/play/videos/1205" D:\LYY\Graduation_Project_videos\
```

---

## 6. 结束和不打扰别人

- **结束仿真**：在启动它的窗口按 `Ctrl+C`，或下命令 `quit`。看到 `[PLAY] bye` 就结束了。方式 B 里直接关掉 PowerShell 窗口也会结束。
- **检查自己还有没有残留的仿真**：

  ```bash
  ps -u $USER -o pid,etime,args | grep source.w_play | grep -v grep
  ```

  没有输出 = 干净。如果有，记下第一列的数字（PID），只停**这一行**：`kill -INT <PID>`，等 10 秒还在就 `kill <PID>`。
- **不要**用 `killall`、`pkill`，也不要停命令里没有 `source.w_play` 的程序——服务器上同一个账户下还有别人的训练和评估。
- 同一时间只开一个实时仿真（第二个会提示 `another interactive session is running`）；机器狗最多 4 只。
- 实时仿真 4 小时后会自动结束，防止忘关。

---

## 7. 常见问题

| 现象 | 原因和办法 |
|---|---|
| `port 8765 is already in use` | 端口被占（可能是别人或你之前没关的）。换端口：`play.sh fault web 1 gram 8766`，隧道也换成 `ssh -L 8766:127.0.0.1:8766 lyy`，浏览器开 `http://127.0.0.1:8766` |
| `another interactive session is running (pid N)` | 上一个仿真没关。确认是自己的后：`kill -INT N` |
| 浏览器打不开 127.0.0.1:8765 | 窗口 1（带 `-L` 的 SSH）被关了或断线了，或者还没出现 `READY`。重新做 2.2 第 1、2 步 |
| 网页打开了但画面不动 | 刷新网页；看窗口 1 有没有 `Traceback`（报错），有就把最后 20 行发给负责的同学 |
| 状态里 `speed` 很低（< 0.5x） | 服务器忙（别人在训练）。减少机器狗数量；方式 C 本来就较慢 |
| 方式 C 没有弹出窗口 | 远程桌面没启动：在 SSH 里运行 `~/bin/start-remote-desktop`（见 vnc.md）；要在**远程桌面里的终端**里运行 play.sh |
| 方式 C 窗口是黑的，日志里有 `cannot present` | 用了 1 号显卡。去掉 `GPU=1` 重新启动（play.sh 默认用 0 号） |
| 方式 C 键盘没反应 | 先点一下 3D 视图；还不行就在终端里打命令，或用 `wctl.sh` |
| `falls` 一直在涨、机器狗反复倒下站起 | 故障太重，一复位就倒。`heal` 或减少故障；想看它倒着的样子就 `nofall on` |
| `unknown actuator` | 电机名写错，格式是 `FL_calf` 这种（腿 + 下划线 + 关节） |
| SSH 输入密码后 `Permission denied` | 密码打错，重输；输入时屏幕不显示是正常的 |
| 连接经常断 | `~/.ssh/config` 里有 `ServerAliveInterval 30` 会好很多；断了就重新连，仿真需要重新启动 |

技术细节（给维护的同学）：程序 `code/gram_w/source/w_play.py`（仓库副本 `03_code/gram_innov/scripts/innov/w/w_play.py`），启动脚本 `scripts/w/play.sh`、`record.sh`、`wctl.sh`、`_play_env.sh`，示例剧本 `sc_play_starter.txt`。物理默认在 CPU 上算（1～4 只狗时比 GPU 快得多，因为 GPU 被训练任务占满），画面用 GPU 渲染；`DEVICE=cuda:0` 可切回 GPU 物理。故障、负载、摩擦、外力的实现方式和 `w_eval.py` 相同；"卡死"用关节限位 + 强刚度驱动实现，轮子只用驱动。
