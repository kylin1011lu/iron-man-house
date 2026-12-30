# 钢铁侠的家 · Malibu House

用 Blender + Python 复刻的马里布海崖住宅。把《钢铁侠》里的海景客厅、弧形楼梯、地下车库和工作台，做成一个可以自己打开、探索和继续修改的 3D 场景。

**[下载完整模型](https://github.com/kylin1011lu/iron-man-house/releases/latest/download/Malibu-House-v22.zip)** · [全部发布版本](https://github.com/kylin1011lu/iron-man-house/releases) · [相机与使用指南](docs/USAGE.md)

![住宅外观](previews/exterior.png)

## 直接打开

1. 下载上面的 **Malibu-House-v22.zip**，解压。
2. 用 Blender 打开 `models/Malibu_22.blend`。本次验证版本为 **Blender 5.2.2 LTS**；其他版本尚未验证。
3. 工程默认显示房屋外观。按小键盘 `0` 切换相机视角；按住鼠标中键旋转视角、滚轮缩放、`Shift` + 中键平移。没有小键盘时可用「View → Cameras → Active Camera」。
4. 想看室内或车库，在「Scene Properties → Camera」切换相机。常用相机见下表。

这是完整的可编辑 Blender 工程，包含几何体、程序化材质、灯光和 65 台相机。无需下载额外贴图、模型或安装插件，也无需启用 Python 自动执行。默认使用实体预览，最终效果请用 Cycles 渲染。

模型放在 **Releases** 下载包中，避免大二进制文件进入 Git 历史。GitHub 的绿色 **Code → Download ZIP** 只含仓库源码与说明，不含模型。无需 Git LFS。

## 场景里有什么

| 场景 | 相机 |
| --- | --- |
| 海崖住宅与泳池 | `EXT_NEAR`、`EXT_PULLBACK` |
| 海景客厅 | `F004`、`LOUNGE_16` |
| 楼梯与中庭 | `ATRIUM`、`ATRIUM_TURN` |
| 卧室 | `SUITE_17` |
| 地下车库与车辆 | `GARAGE`、`FLEET_21` |
| 工作台 | `BENCH_17`、`DESK_22` |
| 方舟反应堆纪念盒 | `HEART_22` |

![海景客厅](previews/living-room.png)
![海景卧室](previews/bedroom.png)
![地下车库](previews/garage.png)
![工作台](previews/workshop.png)
![纪念盒](previews/arc-reactor.png)

以上为本项目的既有模型渲染图，不是电影截图。部分展示图使用了单独的曝光或构图设置，直接按 F12 不保证逐像素一致。

## 渲染一张图

解压下载包后，在包含 `models/` 和 `scripts/` 的目录执行：

```sh
blender --background --factory-startup --disable-autoexec models/Malibu_22.blend --python-exit-code 1 --python scripts/render.py -- --camera EXT_NEAR --device CPU --width 1920 --samples 32 --output renders/exterior.png
```

macOS 若没有 `blender` 命令，换成 `/Applications/Blender.app/Contents/MacOS/Blender`。支持的 GPU 后端为 `METAL`、`CUDA`、`OPTIX`、`HIP`、`ONEAPI`，须与本机硬件及 Blender 支持匹配；本次实际试渲使用 `METAL`。脚本只输出图片，不保存对工程的修改。

## 仓库结构

- `scripts/`：当前模型的渲染、检查与公开副本整理脚本。
- `docs/`：使用说明、模型检查记录。
- `previews/`：模型渲染预览。
- `archive/modeling/scripts/`：历史建模、镜头和检查源码，供学习与查阅。
- `models/`：下载模型后的存放位置，模型本体在 Releases。

**历史脚本不是从零一键重建入口。** 迭代过程中使用的旧版 `.blend`、中间报告与参考图不包含在仓库中。需要编辑时请从发布的第 22 版工程开始；历史脚本的依赖说明见 [archive/modeling/README.md](archive/modeling/README.md)。

## 许可与来源

本项目的原创代码、模型制作成果及渲染图采用 [MIT License](LICENSE)，欢迎学习、修改和分享，请保留许可声明。模型由 Python/Blender 建模流程制作，原制作过程使用 GPT 辅助。

这是受电影启发的非官方同人复刻，隐藏空间和部分尺寸按可见画面推定，不是官方原始模型或建筑施工图。许可不授予第三方角色、商标及既有设计的权利，详见 [NOTICE](NOTICE)。公开工程已移除制作时打包的电影参考帧；不包含电影片段、配乐、配音或字体文件。

## English

An unofficial, editable Blender reconstruction of Tony Stark's Malibu house, built with Python and GPT assistance. Includes the cliffside exterior, living spaces, stairs, garage, vehicles, workshop and arc-reactor keepsake.

**[Download the model](https://github.com/kylin1011lu/iron-man-house/releases/latest/download/Malibu-House-v22.zip)**, unzip, and open `models/Malibu_22.blend`. Verified with Blender 5.2.2 LTS. No external textures or linked model libraries are required. Source archives are provided for study; rebuilding the entire revision history is not supported. Original contributions are MIT licensed; third-party IP is excluded. See [NOTICE](NOTICE).
