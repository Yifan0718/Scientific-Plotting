# 离线照片来源与许可

原始PNG从 **scikit-image v0.25.2** 固定标签取得，作为离线可分发的真实照片。原图保持下载内容；校验值见 [ASSET_SOURCES.json](ASSET_SOURCES.json)。

| 文件 | 作者 / 来源 | 许可 | 证据 |
|---|---|---|---|
| assets/reference/camera.png | Lav Varshney | CC0-1.0 | [官方Camera说明](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.camera) |
| assets/reference/astronaut.png | NASA | 公有领域 | [官方Astronaut说明](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut) |

官方说明将当前Camera照片归于Lav Varshney并明确为CC0，同时记载它从0.18起替换此前样本；Astronaut说明记录NASA来源与公有领域状态。

## 固定下载地址

- [Camera v0.25.2 PNG](https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/camera.png)
- [Astronaut v0.25.2 PNG](https://raw.githubusercontent.com/scikit-image/scikit-image/v0.25.2/skimage/data/astronaut.png)
- [CC0 1.0法律文本](https://creativecommons.org/publicdomain/zero/1.0/legalcode)

## SHA-256

~~~text
camera.png
b0793d2adda0fa6ae899c03989482bff9a42d3d5690fc7e3648f2795d730c23a

astronaut.png
88431cd9653ccd539741b555fb0a46b61558b301d4110412b5bc28b5e3ea6cb5
~~~

assets/demo/由[make_demo.py](make_demo.py)施加指定高斯模糊生成；参数、来源SHA、输出SHA与Pillow版本见[DEMO_PROCESSING.json](DEMO_PROCESSING.json)。复用时保留本文件，便于后续核对来源与处理过程。
