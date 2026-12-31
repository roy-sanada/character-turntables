# Character Turntables · 角色 360° 转台展厅

多位角色共用一个展示仓库，发布到 GitHub Pages 后是一个展厅网址：
首页选角色，点进去就是该角色的 360° 转台（左右拖动旋转、上下拖动看放大后的头脚、
滚轮/双指缩放、回到正面、浅深舞台切换；新角色页带球形控制）。

## 结构

```
index.html          展厅首页（由 tools/add_character.py 按 characters.json 生成，勿手改）
characters.json     角色清单
vice/               薇思 Vice：index.html 转台 + preview.webp 八视角预览
mature/             麦卓 Mature：index.html 带模型切换（默认豆包版，可切 Muse 版），
                    frames-doubao.js / frames-muse.js 两套帧按需加载，只下载选中的一套
char010/            艾莉亚・星语 char_010：单腿后抬姿势转台（球形控制，ai-pose-gallery 选人选动作新手包实测案例）
tools/add_character.py  添加/更新角色并重建首页
tools/build_model_switcher.py  把同一角色的多模型转台合成带切换按钮的页面
```

每个角色一个文件夹，网址形如 `https://<用户名>.github.io/character-turntables/vice/`。

## 发布到 GitHub Pages

1. 新建公开仓库 `character-turntables`，把本文件夹内容全部上传到仓库根目录。
2. Settings → Pages → Source 选 Deploy from a branch，分支 `main`、目录 `/ (root)`。
3. 等一两分钟，展厅网址为 `https://<用户名>.github.io/character-turntables/`。

## 添加新角色

先用 sprite-turntable 工具链打包好该角色的单文件转台 HTML 和八视角预览图，然后：

```bash
python3 tools/add_character.py --slug <小写英文名> --name-zh <中文名> --name-en <英文名> \
    --html <转台.html> --preview <预览.webp>
```

脚本会建好角色文件夹、给转台页加上「← 全部角色」返回链接、更新 characters.json
并重建首页。把改动提交到仓库，Pages 会自动更新。同名 slug 再次运行即更新该角色。

转台由 [sprite-turntable](../sprite-turntable-muse) 工具链生成：四视图定妆图 →
Muse 生成环绕视频 → 抽 72 帧抠透明底 → 打包单文件离线 HTML。
