from utils.generatecode import tool_code_getreturn
from utils.userquerydecompose import get_decompose
from utils.DAGAnalyze import get_DAG
from utils.DAGTransfer import DAG_to_Task_sequence
from utils.FinalAnswer import answer
from llm.llm import LLM





def GFAA_agent_run(user_query,data_path):
    llm = LLM('qwen-plus')
    #由于agent统一继承了agent.base_agent里的class BaseAgent(ABC)，因此agent都需要在初始化的时候传入一个llm
    #得到self.llm之后，就能在agent各自的类里的函数使用self.llm.generate(prompt=prompt),直接返回输出的文本

    decompose_task, = get_decompose(llm,user_query,data_path)#由尹一凡负责get_decompose()
    '''
    get_decompose()通过输入用户的问题user_query，以及问题可以利用的数据目录路径data_path；
    把用户问题分解成3-6个子任务，每个子任务层层递进，最终实现用户问题；
    要在get_decompose()通过多设置几个agent，实现“反思、优化、金融专业分析”的功能：

    反思：后面的子任务是否有缺失的数据、文件没有在前置的子任务中获得？
    是否需要获取一些前置信息，例如目录路径里有哪些文件，都是什么类型？sqlite还是csv还是json？dataframe等表格都有哪些列名，以及列的值类型是什么？

    优化：是否有一些子任务可以合并？例如获取文件夹目录下的文件信息，以及对sqlite文件、csv文件的列解析，是否可以放在同一子任务？
    对于可以合并到同一子任务的尽可能合并，对于需要前置信息才能准确处理任务的，要清晰、合理的划分为不同子任务。

    金融专业分析：哪些子任务中可以加入金融建模，以及金融相关的公式推理？
    例如两股票的相关性？哪些因素对股价有影响？这些问题能够使用专业的数学公式和金融公式进行分析，以获得更严谨的答案？
    需要把加入的金融模型、数学公式，融合到对应的子任务中，并清晰的表达出来。
    '''
    #decompose_task是一个纯文本，由多段文字组成，分别是：
    #[task1:什么什么内容，task2：什么什么内容，task3：什么什么...]
    #任务编号从task1开始，每一个子任务的内容放在单独一个段落里，并且避免使用markdown、以及复杂混乱的格式。



    subtask_DAG = get_DAG(llm,user_query,decompose_task)  #由haitao负责get_DAG()
    #subtask_DAG是一个字典，你需要确保get_DAG()里的大语言模型能输出一个格式正确的json字典。
    '''
    根据上面生成的decompose_task以及最开始的user_query，生成一个subtask_DAG；
    subtask_DAG格式是一个json字典数据，参考如下：
    {
  "task1": {
    "dependent_on": null,
    "dependent_reason": "必须先建立数据底座，才能开展后续分析",
    "task_content": "扫描本地指定目录下的 SQLite 文件，列出所有含日期列与收盘价列的表，输出可用表清单及字段结构，为下游选股与提取提供依据"
  },
  "task2": {
    "dependent_on": "task0",
    "dependent_reason": "需要知道哪张表可用，才能从中提取行情",
    "task_content": "根据 task0 给出的表清单，读取并筛选出包含中国银行（601988）与好太太（603848）日 K 数据的两张表（或同一张表），导出日期、收盘、成交量三列，生成标准化 CSV 供后续对齐与计算"
  },
  "task3": {
    "dependent_on": "task1",
    "dependent_reason": "两只股票日期范围可能不一致，需先对齐",
    "task_content": "将 task1 生成的两份 CSV 按日期内连接合并，缺失交易日用前一交易日补空，得到同一天期的对齐序列，输出 merged.csv 作为相关性计算的输入"
  },
  "task4": {
    "dependent_on": "task2",
    "dependent_reason": "只有在同一天期序列上才能计算统计量",
    "task_content": "针对 task2 的 merged.csv，计算中国银行与好太太收盘价的 Pearson 相关系数，同时输出 p-value 与判定结果（正相关 / 负相关 / 不显著），并把结果写进 result.json"
  }
  },
  必须包含每个子任务的前置依赖子任务"dependent_on"（直到前置依赖子任务完成，才开始下一个子任务）；
  以及依赖这些子任务的原因"dependent_reason"（数据依赖、文件依赖、数学公式依赖、目录解析依赖、或者表头表数据解析依赖...等原因）；
  以及每个子任务各自的任务内容"task_content"（在前面已经得到的decompose_task的基础上，根据依赖关系，进一步完善和修改各个子任务的内容）

    '''

    task_list = DAG_to_Task_sequence(subtask_DAG)
    #把这个subtask_DAG字典，变成一个list['task1','task2',['task3',task4]...],顺序就是执行任务的顺序。

    input_result = {}                       # 1. 放到循环外，只初始化一次
    for task_key, sub_task in subtask_DAG.items():
        # 2. 统一依赖为列表
        dep = sub_task['dependent_on']
        dependent_tasks = [dep] if isinstance(dep, str) else (dep or [])

        # 3. 把上游已算出的结果收集进来
        upstream = {t: input_result.get(t, '') for t in dependent_tasks}

        #this_task其实就是从subtask_DAG中截取出当前要处理的子任务内容
        this_task = {task_key: sub_task}
        task_id = int(task_key.replace('task', ''))   # 兼容 task10/task101 等

        # 4. 调大模型
        output_result, subtask_DAG = tool_code_getreturn(
            llm, user_query, subtask_DAG, this_task, upstream, task_id)

        # 5. 把当前结果写回总池子，供下游使用
        input_result[task_key] = output_result

    answer_output = answer()

    

