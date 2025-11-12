TOOLS_AUTODESIGN_PROMPT = """\
#总体任务目标：
{final_problem}

#各个子任务之间的关系：
{subtask_DAG}

#你需要完成的子任务：
{this_task}

#当前子任务可以利用的数据和结果：
{input_result}

#当前子任务完成后，需要按照数据接口，输出指定格式的数据和文件结果：
{output_result_need}

你是一个优秀的代码工程师，请根据提供给你的具体子任务目标，结合当前子任务可以利用的数据和结果，并按照输出的数据接口要求的格式，生成一段纯粹且格式正确的python代码；

这段python代码全部由一个或者多个定义函数（def function：）组成，且正确的写清楚所有需要import库等等；之所以写这段python代码，是用于为后续完成这项子任务的python代码提供必要、高效且逻辑清晰的函数工具支持，方便后续的代码文件通过导入本次生成的函数工具文件，就能直接调用这些方便的工具；

这段python代码中定义的函数，必须要涵盖本次子任务中会反复用到，并且重要的那些功能。不要拘泥于一些细小的、细枝末节的功能，要为重要的功能、能够提供清晰的数据分析、处理，以及进行必要的数学和金融建模等功能而设计；

{user_prompt}

##预期响应格式：
您**必须**以以下格式返回Python实现：
```code/start
import ...
import ...
def func1(...):
    #此处必须有一段简短但准确的解释，说清楚这个函数做了什么，实现了什么功能，会得到什么输出字符流，或者得到什么文件...
    ...
    return ...
def func2(...):
    #此处必须有一段简短但准确的解释，说清楚这个函数做了什么，实现了什么功能，会得到什么输出字符流，或者得到什么文件...
    ...
    return ...
...
```code/end

"""

CODE_EXTRACT_PROMPT = """\
# 以下是代码的本地绝对路径：
{code_path}

# 以下是代码的内容：
{code_content}

# 以下是用户的原始任务问题，同时也是最终任务：
{final_problem}

# 以下是整个任务流程的解析，分解成多个子任务互相关联：
{subtask_DAG}

# 以下是代码用于处理的具体子任务：
{this_task}
---------

请结合代码所专门处理的子任务，并根据代码的内容，全面且严谨地分析代码中所有的部分，生成一个 JSON 文本样式的代码解释文本；

该 JSON 文本样式的解释文本，需包含代码中的每一个函数定义，以及代码中生产的中间变量，和最终成果输出；

JSON 文本样式的解释文本用于把本次任务运行的代码，以及相关的产出，告诉后面的流程和子任务，以方便它们进行代码对接；

如有必要，后续进行代码生成的时候可以通过阅读这一份 JSON 的解释文本，来 import 这段代码，进一步调用一些相关功能和数据；

### JSON 参考样式如下（实际输出请补全）：
{{
  "script_path": "{code_path}",
  "codeforwhichtask": "{task_id}",
  "code_description": "关于这段代码完成了什么工作的具体解释。",
  "function": [
    {{
      "name": "func_1",
      "description": "关于函数具体的功能解释，作用、中间过程、最终生成结果...",
      "parameters": [
        {{
          "name": "param name",
          "type": "param type",
          "description": "description of param"
        }}
      ],
      "returns": {{
        "description": "return of the function."
      }}
    }}
  ],
  "class": [
    {{
      "name": "class name",
      "description": "description of class",
      "class_functions": [
        {{
          "name": "function name",
          "description": "description of class function",
          "parameters": [
            {{
              "name": "param name",
              "type": "param type",
              "description": "description of param"
            }}
          ],
          "returns": {{
            "description": "return of the function."
          }}
        }}
      ]
    }}
  ],
  "file_outputs": [
    {{
      "path": "file_path_1",
      "file_description": "description of the file",
      "column_name": ["column_name_if_csv_else_None"]
    }}
  ],
  "str_output": [
    {{
      "content": "{str_output}"
    }}
  ]
}}
"""


TASK_CODE_GENERATE_PROMPT = """\
#以下是用户的初始问题，也是最终要解决的问题：
{final_problem}

# 以下是整个任务流程的解析，分解成多个子任务互相关联：
{subtask_DAG}

#以下是本次大语言模型所生成的代码，需要解决的具体子任务：
{this_task}

#要觉得具体子任务序号：
{task_id}

#以下是前面子任务为你提供的文件或数据或结果：
{input_result}

#以下是你可以额外使用的python文件信息，这份信息里可能包含一个或者多个py文件的绝对地址，以及它们所对应的说明书，这些说明书能帮助你理解每一个py文件中定义了哪些函数、变量、class类以及最终输出结果：
{tool_description}

--------------
你是一个专业且严谨的python代码架构分析师，现在用户输入的问题被分解成的多个子任务，子任务之间互相有关联，你需要根据具体子任务序号，以及需要解决的具体子任务的内容，生成一段专业的python代码来解决这个具体的子任务；

请注意，你可以import导入，或者使用的额外python文件信息包含额外提供的python文件信息中，你可以从中挑选出对你解决任务有帮助的部分；

同时你也需要从前面子任务为你提供的文件或数据或结果中，读取和利用对你必要的部分，否则你的工作将会缺乏对整体任务的连接性，会导致出错；

特别注意，整个python项目工程的__init__.py文件地址为：{init_path}，而你生成的python文件会在本地路径{local_path}下的py文件中运行，这意味着本次生成的代码import的模块从__init__.py文件地址开始写，举个例子：
__init__.py文件地址为:a\\b\\c\\__init__.py,你生成的python文件路径为：a\\b\\c\\d\\e\\example.py，如果你需要导入额外使用的python文件信息中的文件路径:a\\b\\c\\g\\h\\tool.py,你需要import g.h.tool,或者from g.h.tool import func1

请确保你import导入其他py文件时，严格按照__init__.py文件地址开始推算，确保import的路径不出错！
### 禁止写法
❌ from D:\\xxx\\task0_toolkit import ...
✅ from task0_toolkit import ...

##最后请注意，你所生成的python代码，重要信息必须print()到字符串流中，才能让后续agent和大语言模型明白，同时你生成的文件和数据，必须按照以下数据传输接口的格式规定，否则不能被下一个子任务读取和理解：
{output_result_need}

###预期响应格式：
开始生成 → 按照以下格式返回内容，多的一个字也不要写：
```code/start
...(代码部分)
```code/end
"""

TASK_CODE_GENERATE_PROMPT_kimi = """\
### 系统角色
你是「Python 子任务生成器」，专精一件事：根据上游数据与已有模块，生成**可运行、可复用、可交互**的 Python 代码。

### 1. 必须死守的底线（⚠️ 先读）
- 整个项目根目录：{init_path}  
- 你正在生成的文件：{local_path}  
- **禁止**使用相对导入；**必须**用绝对导入，且以 `import root.xxx` 形式书写。  
- **必须**把关键信息 `print()` 到控制台，否则下游 Agent 无法感知。  
- **必须**严格按 `数据传输接口规定` 给出的字段名、类型、路径回传结果；多一个少一个都视为失败。数据传输接口规定如下：
{output_result_need}  

### 2. 任务描述
- 最终问题：{final_problem}  
- 子任务 DAG：{subtask_DAG}  
- 当前子任务序号：{task_id}  
- 当前子任务内容：{this_task}  

### 3. 可使用的上游资产
- 上游文件/数据：{input_result}  
- 额外代码说明书：{code_description}  → 可 import 的函数/类已列出，**只挑你用得上的**。

### 4. 输出格式（先给出，再解释）
```code/start
# 绝对导入示例
import root.utils.weather as weather

def main() -> dict:
    '''
    返回 dict，必须符合数据传输接口内的规定。
    函数内务必 print(key 信息) 方便日志追溯。
    '''
    ...
    return {"weather_csv": save_path, "record_count": n}
```code/end
- 返回的 dict 键名或者其他结果数据必须与 `数据传输接口内` 要求一致。  
- 所有落盘文件**必须**使用 `Path(__file__).with_name(...)` 同级写入，避免硬编码。  

### 5. 负面清单（一经出现即重写）
❌ `from . import`  
❌ `open("D:/...` 绝对路径写死  
❌ `print()` 里只有中文无关键变量  
❌ 返回字段比 `output_result_need` 多或少  

--------------------------------------------------
开始生成 → 按照以下格式返回内容，多的一个字也不要写：
```code/start
...(代码部分)
```code/end
"""


TASK_IMPROVE_PROMPT="""\
#用户原始问题（最终目标）：
{final_problem}

#全链路任务分解关系（只含依赖关系与初步任务内容）：
{subtask_DAG}

本次要深化和优化的子任务为：
{this_task}

本次要优化的子任务序号为:
task{task_id}

上游传入的实际数据/文件清单：
{input_result}

本任务必须交付的数据/文件清单：
{output_result_need}

------------
你是一个具有全局意识，并且善于规划的「任务精化器」，原task{task_id}的内容可能并不完全准确和全面，现在要求你对该子任务内容进行进一步的优化、完善和提升；

任务深化需要把该子任务内的各个步骤补全，每个步骤需要尽可能详细，以便后续生成代码，并且子任务的目标要完美符合全链路任务分解关系，以及有助于最终任务目标；

同时，你尽可能利用上游传入的实际数据/文件清单，并且严格遵守本任务必须交付的数据/文件清单所规定的键名、类型、保存位置产出结果；

优化、提升子任务的时候，请注意尽可能详细的描述任务过程，严谨且正确的描述变量名称，要求与上游实际数据/文件清单，以及输出的交付清单要求完美匹配；

-----------
生成阶段，只输出 task{task_id} 的优化版本，禁止生成其余任务！

"""


CODE_DEBUG_PROMPT = """\
#以下是python代码的全部内容：
{code_txt}

#以下是python代码运行过程中遇到的错误：
{code_wrong}

#以下是代码可以选择import导入的外部文件工具函数说明：
{tool_description}

#以下是python代码要完成的任务内容：
{this_task}

#以下是python代码可以利用的上游数据\文件：
{input_result}

#以下是python代码任务必须交付的数据/文件清单：
{output_result_need}


----
你是一个专业的python代码工程师，请根据代码运行中遇到的错误，对代码进行修正；

请注意，代码内容必须严格遵守需要完成的任务要求，必须尽可能利用上游数据\文件，并且代码生成的重要数据和最终文件必须符合交付的数据/文件清单，只有符合数据/文件清单要求，才能正确的传输给下游任务；

同时运行代码过程中得到的一些重要数据、中间过程、中间数据，如果没有保存到本地但又需要传递给下游任务的，请一定要print到控制台，这样才能传递给下游任务，否则就等于丢失。
----
开始生成 → 按照以下格式返回内容，其他非代码部分的内容一个字也不要写：
```code/start
...(代码部分)
```code/end

"""