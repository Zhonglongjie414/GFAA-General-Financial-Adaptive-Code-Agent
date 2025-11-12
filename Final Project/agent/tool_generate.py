from agent.base_agent import BaseAgent
from prompt.template import TOOLS_AUTODESIGN_PROMPT,CODE_EXTRACT_PROMPT,TASK_CODE_GENERATE_PROMPT,CODE_DEBUG_PROMPT
import os
from pathlib import Path

class ToolGenerate(BaseAgent):          # 类名顺手驼峰一下，不改也行
    def __init__(self, llm):
        super().__init__(llm)
    
    def code_generate_3times(self,prompt='',task_id=0,ntimes=3,save_path=''):
        n = 0
        while n < ntimes:
            try:
                txt = self.llm.generate(prompt=prompt)
                if "```code/start" not in txt or "```code/end" not in txt :
                    n += 1
                    if n <ntimes:
                        continue
                    else:
                        raise ValueError(f"生成任务{task_id}的代码失败")
                    # 1. 按固定标记劈成三段，取中间那段
                code_txt = txt.split("```code/start")[1].split("```code/end")[0].strip()
                save_path.write_text(code_txt, encoding="utf-8")
                print(f"已保存任务{task_id}的代码为绝对路径:\n{save_path}")
                return code_txt
            except Exception as e:
                 raise ValueError(f"生成任务{task_id}的代码失败：", e)

    def get_tool(self,                                    # 无默认值 → 放最前
                 final_problem: str = '',
                 subtask_DAG: str = '',
                 this_task: str = '', 
                 input_result: str = '',
                 output_result_need: str = '',
                 user_prompt: str = '',
                 task_id:int = 0):
        prompt = TOOLS_AUTODESIGN_PROMPT.format(final_problem=final_problem,
                                                subtask_DAG=subtask_DAG,
                                                this_task=this_task,
                                                input_result=input_result,
                                                output_result_need=output_result_need,
                                                user_prompt=user_prompt)
        # 4. 写入文件（同级目录 toolkit.py）
        result_dir = Path(__file__).with_name(f"result").resolve()
        result_dir.mkdir(exist_ok=True)
        # 构造保存路径
        save_path = result_dir / f"task{task_id}_toolkit.py"
        code_txt = self.code_generate_3times(prompt=prompt,task_id=task_id,save_path=save_path)
        return code_txt,save_path
    
    def code_extract(self,taskid:int = 0,
                     this_task:str = '',
                     code_save_path:str = '',
                     code_content:str = '',
                     final_problem:str = '',
                     subtask_DAG:str = '',
                     str_output:str = ''
                     ):
        prompt = CODE_EXTRACT_PROMPT.format(code_path=code_save_path,code_content=code_content,
                                            final_problem = final_problem,
                                            subtask_DAG=subtask_DAG,
                                            this_task=this_task,
                                            task_id=taskid,
                                            str_output = str_output)
        description_txt = self.llm.generate(prompt=prompt)
        # 4. 写入文件（同级目录 toolkit_description.py）
        result_dir = Path(__file__).with_name(f"result").resolve()
        result_dir.mkdir(exist_ok=True)
        # 构造保存路径
        save_path = result_dir / f"task{taskid}_toolkit_description.txt"
        save_path.write_text(description_txt, encoding="utf-8")
        print(f"已保存任务{taskid}的工具解析文本到以下路径:\n{save_path}")
        return description_txt,save_path
    
    def code_generate(self,final_problem:str = '',subtask_DAG:str = '',this_task:str = '',task_id:int = 0,
                      input_result:str = '',
                      tool_description:str = '',
                      output_result_need:str = ''
                      ):
        init_path = Path(__file__).resolve().parent.parent / '__init__.py'
        local_path = Path(__file__).with_name(f"result").resolve() / f'task{task_id}_maincode.py'
        prompt = TASK_CODE_GENERATE_PROMPT.format(final_problem=final_problem,
                                                  subtask_DAG=subtask_DAG,
                                                  this_task=this_task,
                                                  task_id=task_id,
                                                  input_result=input_result,
                                                  tool_description=tool_description,
                                                  init_path=init_path,
                                                  local_path=local_path,
                                                  output_result_need=output_result_need
                                                  )
        code_txt = self.code_generate_3times(prompt=prompt,task_id=task_id,save_path=local_path)
        return code_txt,local_path
    
    def code_debug(self,code_txt,tool_description,code_wrong,this_task,input_result,output_result_need,task_id,save_path):
        prompt = CODE_DEBUG_PROMPT.format(code_txt=code_txt,code_wrong=code_wrong,tool_description=tool_description,
                                          this_task=this_task,input_result=input_result,output_result_need=output_result_need)
        code_debug_txt = self.code_generate_3times(prompt,task_id,ntimes=3,save_path=save_path)

        return code_debug_txt

        


        

        
            
    
