# 打开、浏览与渲染

## 下载什么

[模型发布包](https://github.com/kylin1011lu/iron-man-house/releases/latest/download/Malibu-House-v22.zip) 解压后包含完整工程、预览、说明、许可和当前渲染脚本，可以独立使用。仓库的历史建模源码另外保存在 `archive/modeling/`。

- 格式：`.blend`，完整可编辑场景。
- 已验证版本：Blender 5.2.2 LTS。
- 单位：米。
- 渲染器：Cycles。
- 材质与灯光：已包含，主要为程序化节点材质。
- 外部依赖：没有外链模型、参考贴图、外部字体或插件依赖。
- 导出：当前没有附带 GLB / FBX / OBJ。自行导出这些格式时，程序化材质、灯光和部分 Blender 特性可能需要转换或烘焙。

## 浏览房子

默认打开为外观相机 `EXT_NEAR`，使用实体预览以方便编辑。实体预览不显示最终材质效果。切换到渲染预览或按 `F12` 可查看 Cycles 效果；完整场景较复杂，首次渲染需要加载几何体与材质。

在场景属性的 Camera 字段切换相机，也可以在 Outliner 选择相机后按 `Ctrl` + 小键盘 `0`。单独按小键盘 `0` 是进入或退出当前相机视角，不是切换相机。

| 想看哪里 | 建议相机 |
| --- | --- |
| 房屋整体 | `EXT_NEAR`、`EXT_PULLBACK`、`SITE_13` |
| 客厅 | `F004`、`LOUNGE_16`、`LIVING_REVERSE` |
| 楼梯 | `ATRIUM`、`ATRIUM_TURN`、`ATRIUM_LANDING` |
| 卧室 | `SUITE_17`、`BEDROOM` |
| 车库 | `GARAGE`、`GARAGE_DOOR`、`FLEET_21` |
| 工作台 | `BENCH_17`、`DESK_22`、`WORKSHOP_16` |
| 反应堆纪念盒 | `HEART_22` |

完整相机名称见 [model-info.json](model-info.json)。移动纪念盒整体可选 `Heart.Root`。玻璃罩在实体预览中以线框显示是原工程设置，渲染时仍有玻璃边缘与反射。

## 命令行渲染

在解压后的目录运行：

```sh
blender --background --factory-startup --disable-autoexec models/Malibu_22.blend --python-exit-code 1 --python scripts/render.py -- --camera DESK_22 --device CPU --width 1920 --samples 32 --output renders/workshop.png
```

Apple Silicon 可将 `CPU` 换为 `METAL`；NVIDIA 可尝试 `OPTIX` 或 `CUDA`；AMD / Intel 的后端取决于硬件和 Blender 支持。CPU 是跨设备默认值，GPU 后端未全部实测。脚本固定使用约 2.39:1 的横屏比例，与原工程静帧一致。

macOS 完整命令示例：

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup --disable-autoexec models/Malibu_22.blend --python-exit-code 1 --python scripts/render.py -- --camera EXT_NEAR --device METAL --width 1920 --samples 32 --output renders/exterior.png
```

## 检查与校验

发布页同时提供 `SHA256SUMS.txt`，可校验下载包。解压后，`docs/model-info.json` 记录 `.blend` 的 SHA-256、对象数量和相机列表。

```sh
blender --background --factory-startup --disable-autoexec models/Malibu_22.blend --python-exit-code 1 --python scripts/inspect_model.py -- docs/local-inspection.json
```

公开版移除了制作时的 11 张电影参考图片和相机背景，保留模型、材质、灯光和相机。三台 `BAY_*` 相机的数据可能仍显示来源文件名 `Malibu_12.blend`，这是追加数据的历史来源标记，不是需要加载的外链库。

本次检查涵盖独立打开、数据依赖检查和低分辨率 Metal 试渲；没有逐一重新渲染全部 65 台相机，也没有验证其他 Blender 版本或其他 3D 软件的导入结果。
