# 中国个人开发者上线与收款手册

**非法律、财务或税务建议。** 本仓库只整理公开发布的官方页面，不代表维护者办过备案或收过款。费率、限额和政策会变。核对日期过了，或页面和官方原文不一致时，以官方为准。

一句话：用官方页面帮你判断要不要备案，以及没有营业执照时有哪些收款路径可以核对。

给谁用：想把小网站、小程序或小工具放到线上，但没有营业执照，也不清楚备案和收款怎么办的中国个人开发者。

在线阅读：<https://bearkid6.github.io/golive-cn/>

站点文件已经在 `docs/`。当前推送用的令牌不能改仓库设置（接口返回 403），所以 Pages、主页和 Topics 需要仓库所有者在网页上点一次：

1. Settings → Pages：Source 选 Deploy from a branch，Branch 选 `main`，文件夹选 `/docs`，保存。
2. 仓库 About：Website 填 `https://bearkid6.github.io/golive-cn/`。
3. Topics 填：`indie-hacker`、`payment`、`icp`、`china`、`developer-guide`、`agent-skills`、`chinese`。

## 目录

- [快速决策](#快速决策)
- [决策流程图](#决策流程图)
- [核对日期](#核对日期)
- [贡献](#贡献)
- [许可](#许可)

页面里还有完整的备案判断表、收款对照（可筛选）、常见问题和灰色方案说明。数据在 [`data/`](data/) ，页面由这些文件生成。

## 快速决策

- 网站解析在中国内地：先看 [要不要备案](https://bearkid6.github.io/golive-cn/#filing)。
- 个人小程序里卖工具类虚拟商品：看 [个人虚拟支付](https://bearkid6.github.io/golive-cn/#pay-wechat-virtual-individual)。
- 没有营业执照、想收国内用户的钱：看 [收款方式](https://bearkid6.github.io/golive-cn/#payments)，筛「个人可看」。
- 想收境外用户的钱：同一页筛「海外」。Stripe 的支持名单不含中国大陆。
- 有人推荐四方、易支付或个人码：只读 [风险说明](https://bearkid6.github.io/golive-cn/#risks)，仓库里没有接法。

## 决策流程图

```mermaid
flowchart TD
  start["先写清四件事：产品放在哪、服务器在哪、收不收费、主体是什么"]
  start --> form{"产品放在哪里"}
  form -->|"爱发电、面包多等平台"| platform["先看平台帮助页的费率和提现。所得可能要自行申报"]
  form -->|"微信小程序"| mp["按微信小程序备案指引办理"]
  form -->|"自有网站或独立应用"| host{"域名解析到哪里"}
  host -->|"中国内地"| icp["办理非经营性 ICP 备案。若收费，再看经营许可"]
  host -->|"境外"| oversea["接入商帮助通常写不做 ICP 备案。公安备案另有说法"]
  mp --> charge{"是否向用户收费"}
  icp --> charge
  oversea --> charge
  charge -->|"不收费"| free["完成该办的备案，不要接灰色收款"]
  charge -->|"已有个体户或公司"| licensed["按微信、支付宝公示的行业费率申请，以核准记录为准"]
  charge -->|"没有营业执照"| who{"主要向谁收费"}
  who -->|"小程序内的工具类虚拟商品"| vp["阅读个人虚拟支付文档。月支付限额 10 万元"]
  who -->|"创作订阅或数字内容"| creator["阅读爱发电、面包多的帮助页"]
  who -->|"自有网站上的国内用户"| sitepay["阅读支付宝产品说明。个人额度的具体金额未核实"]
  who -->|"境外用户"| world["Stripe 不支持中国大陆主体。其余看海外对照表"]
  vp --> gray["四方、易支付、个人码聚合：只看风险说明，不要接入"]
  creator --> gray
  sitepay --> gray
  world --> gray
  licensed --> gray
  free --> gray
  platform --> gray
```

同一张图的源文件是 [`data/flowchart.mmd`](data/flowchart.mmd)。

## 核对日期

当前整本手册的核对日期是 **2026-12-17**。每条收款方式和备案来源另有自己的 `checked_at`，写在 [`data/payments.json`](data/payments.json)、[`data/filing.json`](data/filing.json)、[`data/faq.json`](data/faq.json) 和 [`data/risks.json`](data/risks.json)。

核实状态只有三种：

- 已核实：该条的关键数字能在所列官方页面上对上。
- 部分核实：页面打开了，但有的数字没写、两份官方页面不一致，或产品页本次没有完整打开。
- 未核实：不要把空白当成 0，也不要补一个听来的数字。

变更记录见 [CHANGELOG.md](CHANGELOG.md)。

## 贡献

改错或补充官方链接的方法写在 [CONTRIBUTING.md](CONTRIBUTING.md)。发现某一条已经和官方页面不符，请开议题，模板是 [报告过时信息](.github/ISSUE_TEMPLATE/outdated-info.yml)。

不要提交灰色收款的接法、费率猜测，或写成个人经验的句子。

给 AI 编程助手用的流程在 [`skills/golive-cn/SKILL.md`](skills/golive-cn/SKILL.md)。助手应读取 `data/` 里的文件，而不是凭记忆报费率。

## 许可

- 文字、表格、流程图和 `data/` 里的说明： [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.zh)，法律文本见 [LICENSE](LICENSE)。转载或改写请保留本仓库链接，并以相同许可共享改动。
- `scripts/` 和页面里的筛选脚本： [MIT](LICENSE-MIT)。
