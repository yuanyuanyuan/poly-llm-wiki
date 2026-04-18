我现在是/projects/poly-llm-wiki的开发者, 我需要同时开发和测试和将自己的真实的数据放到这个项目里面进行实验.


<structure>
poly-llm-wiki/.planning  // 开发计划和进度相关
poly-llm-wiki/.pytest_cache  // python cache 相关
poly-llm-wiki/.venv // python venv相关
poly-llm-wiki/e2eTestDemoEnv    // 基于poly-llm-wiki/e2eTest的真实模拟环境测试的环境和效果预演.
poly-llm-wiki/e2eTest // poly-llm-wiki的严谨的,基于真实场景一比一还原的e2etest代码和用例.

poly-llm-wiki/docs  // 新建一个docs目录,docs目录存放所有文档,包括开发设计文档,产品设计文档,架构设计文档,测试设计文档,发布release文档,

```将以下内容存放到poly-llm-wiki/docs
poly-llm-wiki/polywiki-design
poly-llm-wiki/polywiki-design/archive
poly-llm-wiki/polywiki-design/docs
```

poly-llm-wiki/productionData // 新建一个productionData目录,这是真实使用poly-llm-wiki功能的地方,也就是用户会通过安装和配置poly-llm-wiki后,用户的真实数据和文档等内容会在这里存放,真实的poly-llm-wiki位置,因为我是poly-llm-wiki的开发者,所以我需要将poly-llm-wiki的源代码和相关测试和设计文档放在同一个仓库,并且我需要随时调试和真人测试poly-llm-wiki实际运行的效果,所以我将自己的真实的文档和数据放到poly-llm-wiki/productionData,作为吃螃蟹的第一人.

poly-llm-wiki/scripts 
poly-llm-wiki/src   //poly-llm-wiki 源代码
poly-llm-wiki/tests  //poly-llm-wiki 单元测试和普通e2e测试代码
poly-llm-wiki/AGENTS.md
poly-llm-wiki/pyproject.toml
poly-llm-wiki/README.md
</structure>

1. 基于(openai/claude或者openharness)harness的设计规则,帮我生成当前目录的CLAUDE.md 文档,并且同时更新当前目录的AGENTS.md文档;
2. 基于(openai/claude或者openharness)harness的设计规则,生成一个rules目录,里面存放的就是各种harness的rules,规则必须分门别类,不同的规则适合不同的场景,少部分的元规则适合全局场景,每次开发或者测试或者commit或者lint的时候需要先动态检查相关的rules,符合rules的要求才可以进行下一步完成当前工作,进入下一步工作.
3. 补充我对harness的基础理解,你可以结合你的训练过的数据和网上最新的数据来补充或者调整,但是原则上应该不会变化太大:
   1. 预备前提信息:
      1. ai大模型 = ai cli 内部的agents或者subagents或者ai cli工具,如claude code cli 或者codex cli ,暂时不包含直接调用ai 大模型api provider的行为.
   2. 在 ai大模型行动之前,把规则写清楚(规则存放在rules目录),这是前馈控制;
   3. 在ai大模型行动之后, 用另外一个ai大模型检查结果,这是反馈机制;
   4. 每次犯错,把经验固化成系统规则,但是需要有独立的ai大模型review任何规则是否冲突或者混乱;
   5. 评估修改的影响范围,匹配相应的严谨度,也就是修改每一个代码或者文档文字,需要知道影响了什么,是否有冲突或者残留修改,也是需要独立的ai大模型进行独立的审核检查;
      1. 如果是修改有bug,会追问一次,这个bug是偶发的,还是规则缺陷导致的? 如果是后者,还需要同时修改规则;
      2. 要注意产出物是一次性的,规则才是永久资产;
4. 最后你对于上述内容,需要进行深度思考,提出我没有考虑到的盲点或者不清晰的地方,你给出修改建议给我review.



需要修改:
productionData的目录还是不要跟源代码放在一起,因为还需要进行git 版本管理,

那么应该是

poly-llm-wiki   ---这是源代码目录

poly-llm-wiki-production-data -- 这是我真实用户的数据仓库目录,可以实践poly-llm-wiki的功能,这里会按照poly-llm-wiki 的产品功能的流程,负责处理用户的数据.



想要确认一次,当前设计里面,是负责管理poly-llm-wiki, 而 poly-llm-wiki-production-data 是poly-llm-wiki生成后的产物并且用户可以存放数据进去形成真正的poly-llm-wiki,

这次的设计里面是否有明确说明清楚这个定义,我怕有混乱, 我建议:

ly-llm-wiki 是一个工具, 这个工具可以生成一个poly-llm-wiki的工具, 然后这个poly-llm-wiki里面就是一个完整的融合了LLM-WIKI理念的产品,用户将数据放到这个产品里面,例如放到里面的raw文件夹,就会有流程进行ingest处理,用户也可以查询和管理里面的数据,达到实现llm-wiki的最终目的,减少用户的外在认知负荷,提升用户的关联认知负荷.


poly-llm-wiki 是工具;

用户利用工具可以生成用户自定义生成的my-wiki;




