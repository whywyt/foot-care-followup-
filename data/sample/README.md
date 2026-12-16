# 示例数据说明

本目录用于存放脱敏后的示例随访数据与图像，仅用于功能演示与算法验证。

## 文件

- `followup_sample.csv`：某模拟患者 6 次随访的创面面积与 Wagner 分级记录。

## 数据规范

| 字段 | 说明 |
| --- | --- |
| visit_date | 随访日期（YYYY-MM-DD） |
| wound_area_cm2 | 创面面积（平方厘米） |
| wagner_grade | Wagner 分级（0-5） |
| depth_mm | 创面深度（毫米） |
| has_infection | 是否感染（0/1） |

> 真实临床数据须经脱敏与伦理审批后方可用于研究，严禁包含可识别个人身份的信息。
