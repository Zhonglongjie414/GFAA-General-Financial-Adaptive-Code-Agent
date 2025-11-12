from agent.tool_generate import ToolGenerate
from agent.task_improve import TaskImprove
from llm.llm import LLM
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

def complete_proctol(output_proctol,str_results,code_txt):
    #根据代码的内容，以及代码生成的字符流，把output_proctol协议框架转化为数据成果
    return output_result

def successful_tool_save():
    return

async def tool_code_getreturn_async(llm:LLM,user_query,subtask_DAG,this_task,input_result,task_id,user_prompt=''):
    #subtask_DAG包含{task1:{dependent on:task0,reason:....(为什么依赖...),task_analyse:...(这个任务做什么...为下游任务几提供什么...)},
    #this_task是本次任务具体做什么
    #input_result是一个数据传输接口，上游任务传过来一些什么数据和公式（包括直接写值、保存到本地路径、数据描述、作用...等等）
    #output_result_need是一份数据传输接口协议，告诉代码要生成一些什么数据，直接赋值，还是保存到本地...
    #task_id是一个int，告诉大模型现在做到哪个子任务环节了
    Tool_Generate = ToolGenerate(llm)

    #深化和调整this_task的步骤
    Task_improve = TaskImprove(llm)
    improve_content = Task_improve.this_task_improve(user_query,subtask_DAG,this_task,task_id,input_result,output_result_need)
    subtask_DAG[f'task{task_id}']['task_analyse'] = improve_content
    this_task = improve_content

    tool_txt,save_path = Tool_Generate.get_tool(user_query,subtask_DAG,this_task,input_result,output_result_need,user_prompt,task_id)
    #为什么要把工具按照路径存起来呢？因为好的工具，可以列入成功工具库，后续需要工具的时候可以先从成功库里面用rag筛选
    tool_description_txt,tool_description_save_path = Tool_Generate.code_extract(task_id,this_task,save_path,tool_txt,user_query,subtask_DAG)
    #保存code以及记录保存路径，是为了方便后续用子进程运行这段python代码，并搜集输出的字符流数据，重要的变量和数据一定要print打印出来，才能被后续子任务知道，否则无法被读取
    code_txt,local_path = Tool_Generate.code_generate(user_query,subtask_DAG,this_task,task_id,input_result,tool_description_txt,output_result_need)
    #这一步需要根据返回状态，判断是成功还是失败，如果失败需要进入debug，运行成功0。出现错误	非 0（常见 1，也可能 2、9009 等）
    str_results,return_code = asyncio.run(execute_script_async(local_path, local_path.parent))
    if int(return_code != 0 ):
        #进入debug阶段，反复修改Tool_Generate.code_generate那一步生成的代码
        #修改代码也需要this_task等前置内容，同时需要前一步代码，以及错误
        code_txt,str_results,return_code = asyncio.run(Debug(Tool_Generate,code_txt,str_results,tool_description_txt,local_path,this_task,input_result,output_result_need,task_id))

    if return_code==0:
        #代码执行成功，得到了想要的字符输出流和文件，则需要把生成的工具，归入成功一类
        #输入保存文件夹，把工具python复制一份过去，同时在里面创建一个json字典，里面是描述以及工具绝对路径
        #{代码文件转移，代码路径，说明书路径，说明书转移，200字简要描述代码做了什么}
        #！！！！重中之重
        successful_tool_save(save_path,target_path,)
        
        #同时把输出框架填充完成，变成输出成果
        output_result = complete_proctol(output_result_need,str_results,code_txt)

    #直接按照数据传输协议返回一个json字典，给下游任务使用
    #同时把更新过的subtask_DAG内容也返回
    return output_result,subtask_DAG

def tool_code_getreturn(llm: LLM, user_query, subtask_DAG, this_task,
                        input_result, output_result_need, task_id, user_prompt=''):
    return asyncio.run(
        tool_code_getreturn_async(llm, user_query, subtask_DAG, this_task,
                                  input_result, output_result_need, task_id, user_prompt))







    