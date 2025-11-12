from agent.base_agent import BaseAgent
from prompt.template import TASK_IMPROVE_PROMPT
import os
from pathlib import Path

class TaskImprove(BaseAgent):
    def __init__(self, llm):
        super().__init__(llm)

    def this_task_improve(self,final_problem:str = '',
                          subtask_DAG:str = '',
                          this_task:str = '',task_id:int = 1,input_result:str = '',output_result_need:str = ''
                          ):
        prompt = TASK_IMPROVE_PROMPT.format(final_problem=final_problem,subtask_DAG=subtask_DAG,
                                   this_task=this_task,task_id=task_id,
                                   input_result=input_result,output_result_need=output_result_need)
        improve_task_content = self.llm.generate(prompt=prompt)
        return improve_task_content

