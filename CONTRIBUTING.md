# 贡献

本手册的数字只能来自官方页面。官方指发布该规则的机构或产品自己的网站，例如微信支付、支付宝开放平台、工业和信息化部、省通信管理局、Stripe、Paddle、Lemon Squeezy、Gumroad、PayPal，以及爱发电、面包多自己的帮助页。

## 改一条已经过时的信息

1. 打开官方页面，确认现在的写法。
2. 编辑对应的 `data/*.json`。改数字时同时改 `source_url`、`checked_at` 和 `verification_status`。
3. 页面上没有的金额、限额、到账天数，写成「未核实」，不要用论坛或博客里的数字填上。
4. 两份官方页面不一致时，两句都留下，状态用 `partial`。
5. 运行：

```bash
python3 scripts/build_site.py
python3 scripts/build_site.py --check
```

6. 把数据文件和重新生成的 `docs/index.html` 一起提交。若改了决策图，还要让 `README.md` 里的 Mermaid 与 `data/flowchart.mmd` 完全一致，检查脚本会比对。

## 不要提交这些

- 四方支付、易支付、个人码聚合的接入、部署、接口或商户推荐。风险说明只放在 `data/risks.json`。
- 以个人经历代替来源的句子，例如「我用这个费率收款一年了」。
- 税务筹划、结汇操作、虚假主体注册步骤。
- 没有 `https://` 官方链接的费率。

## 报告过时信息

如果不直接改文件，用议题模板「报告过时信息」写明：哪一条、官方链接、页面现在的写法、你打开的日期。
