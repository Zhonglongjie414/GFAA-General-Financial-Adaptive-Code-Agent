from agent.tool_generate import ToolGenerate
from agent.task_improve import TaskImprove
from llm.llm import LLM
import subprocess
import selectors
import asyncio
from pathlib import Path
import sys

async def execute_script_async(script_path, work_dir):
    python_exe = sys.executable          # 100% 是真实 exe
    stdout_lines, stderr_lines = [], []

    async def read_stream(stream, lines, tag):
        while True:
            line = await stream.readline()
            if not line:
                break
            line = line.decode('gbk',errors='replace')
            #print(f"{tag}:", line, end='', flush=True)
            lines.append(line)

    proc = await asyncio.create_subprocess_exec(
        python_exe, "-u", str(script_path),   # ① 列表传参，无需引号
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(work_dir)
    )

    await asyncio.gather(
        read_stream(proc.stdout, stdout_lines, "STDOUT"),
        read_stream(proc.stderr, stderr_lines, "STDERR")
    )

    return_code = await proc.wait()
    observation = "".join(stderr_lines if return_code else stdout_lines)
    return "The script has been executed. Here is the output:\n" + observation,return_code

async def Debug(Tool_Generate:ToolGenerate,code_txt,str_results,tool_description_txt,local_path,this_task,input_result,output_result_need,task_id):
    n = 0
    while n<3:
        code_debug_txt = Tool_Generate.code_debug(code_txt,tool_description_txt,str_results,this_task,input_result,output_result_need,
                             task_id,local_path)
        #并且这一步，还会覆盖原始代码路径下的py文件
        str_debug_results,return_code = await asyncio.run(execute_script_async(local_path, local_path.parent))
        if return_code == 0:  #表示代码运行成功
            return code_debug_txt,str_debug_results,return_code
        n += 1
        code_txt = code_debug_txt
        str_results = str_debug_results
    return code_debug_txt,str_debug_results,return_code



llm = LLM('qwen-plus')
Tool_Generate = ToolGenerate(llm)
user_query = '我现在有 120 块巧克力，想平均分给 7 个班级，每班再按 3:4:5 的比例发给甲、乙、丙三个小组。甲组总共能拿到几块？'
code_txt,save_path = Tool_Generate.get_tool(user_query)
description_txt,description_save_path = Tool_Generate.code_extract(this_task=user_query,
                           code_save_path=save_path,
                           code_content=code_txt)
code_txt,local_path = Tool_Generate.code_generate(final_problem=user_query,
                            this_task=user_query,task_id=0,code_description=description_txt
                            )
#local_path举个例子，是D:\港科广文件\6000R\Final Project\agent\result\task0_maincode.py
#str_results = execute_script(local_path,work_dir=local_path.parent)
str_results,return_code = asyncio.run(execute_script_async(local_path, local_path.parent))
print(str_results)