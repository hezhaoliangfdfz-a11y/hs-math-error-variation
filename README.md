# 高中数学错题变式训练 Skill

面向高中数学教师的 WorkBuddy 技能。给出一道错题，先判断学生可能卡在哪里，再设计两到三道变式，生成分层练习、教师解析、选题说明和记录表。

**[下载 v0.2.1 独立技能包](https://raw.githubusercontent.com/hezhaoliangfdfz-a11y/hs-math-error-variation/main/hs-math-error-variation-v0.2.1.zip)**　｜　[查看选题规则](hs-math-error-variation/SKILL.md)　｜　[圆锥示例](hs-math-error-variation/references/cone.md)

## 第一次使用

1. 下载上面的 ZIP，解压后保留整个 `hs-math-error-variation` 文件夹。通过 WorkBuddy 的本地技能功能加载，确保 SKILL.md、scripts、assets 等保持原有相对位置。
2. 在对话中上传去掉姓名、学号等信息的题图，说明年级、时间和已学范围。如有学生的典型错误，可附上匿名解题片段。
3. 试用下面的指令。发卷前请复核题目、答案、图形和分页，学生只领取对应学生卷。

> 请用高中数学错题变式技能处理这道题。学生会套用半圆的结论，换成其他圆心角时常出错。每人两题，约 10 分钟。请说明为什么选这两题，给出学生卷、教师解析和离线预览。

## 圆锥示例

三道题分别让学生反求底面半径、辨析整个轴截面与半个轴截面、在圆心角改变后重建弧长关系。

![圆锥练习学生卷](preview.png)

## 本地试跑

从仓库根目录运行，输出目录须尚未存在。Windows 可将 python3 换成 py -3。

```sh
cd hs-math-error-variation
python3 -B scripts/build.py examples/cone.json demo-output
```

- 生成器使用 Python 3.9 或以上版本，仅需标准库，无需安装 TeX Live 或其他技能。离线 HTML 内嵌 KaTeX、字体和 SVG，使用现代浏览器打开。
- Word 使用可编辑公式和 PNG 插图。公式转换支持常用语法，复杂矩阵等有局限。参见[制卷说明](hs-math-error-variation/references/production.md)。
- 题库检索需要使用者自行配置有权限的连接器。样例无需访问题库。请勿把学生作答、账号凭据或未授权的试卷提交到公开仓库。
- 本版为教师试用稿。圆锥样例已在 macOS 上离线生成并检查，尚未覆盖所有 Windows、WorkBuddy 或 WPS 版本。

## 许可

原创代码及说明采用 [MIT](LICENSE)。随包提供的 KaTeX 0.16.22 保留[上游许可](hs-math-error-variation/assets/katex/LICENSE)。第三方题目及教学素材的权利归原权利人所有。

原版 ZIP 的 SHA-256 为 `c7ad087bfdc47e55b00b351d054e58fadaf9e2a4974b03c8e89abd2acda86b92`。

