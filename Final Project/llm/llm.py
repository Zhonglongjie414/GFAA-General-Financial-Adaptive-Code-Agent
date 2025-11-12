import os
import requests
import openai
from dotenv import load_dotenv
import json
load_dotenv()
class LLM:
    #我的openai账户是用google账户登录，网址https://platform.openai.com/api-keys
    #apikey放在了.env文件中
    #我的阿里 DashScope 是用收集好登录的，网址https://bailian.console.aliyun.com/?tab=model#/api-key
    #api_key放在了.env
    usages = []
    model_name_list = [
    'gpt-4.1-mini',
    'qwen-plus',#最长输入995,904，最大输出32,768，价格元/1000token：0.0008元输入，0.002元（非思考）
    'qwen-coder-plus',#最大输入129,024，最大输出8,192，价格元/1000token：0.0035元输入，0.007元输出
    'qwen2.5-72b-instruct',#最大输入129,024，最大输出8,192，价格元/1000token：0.004元输入，0.012元输出
    ]
    def __init__(self, model_name, key=None, logger=None, user_id=None):
        self.model_name = model_name
        self.api_key = key
        if model_name == 'gpt-4.1-mini':
            self.api_base = "https://api.openai.com/v1"
            self.api_key = os.getenv('OPENAI_API_KEY')
        if model_name == 'qwen-plus' or 'qwen-max' or 'qwen-coder-plus' or 'qwen2.5-72b-instruct':
            self.api_key = os.getenv('QWEN_API_KEY')
            self.api_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
        self.client = openai.Client(
            api_key=self.api_key,
            base_url=self.api_base  # 默认就是它，可省略
            )
        
    def reset(self, api_key=None, api_base=None, model_name=None):
        if api_key:
            self.api_key = api_key
        if api_base:
            self.api_base = api_base
        if model_name:
            self.model_name = model_name
        self.client = openai.Client(api_key=self.api_key, base_url=self.api_base)

    def generate(self, prompt, system='', usage=True):
        try:
            if self.model_name in ['qwen-plus', 'qwen-max']:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {'role': 'system', 'content': system},
                        {'role': 'user', 'content': prompt}
                    ],
                    temperature=0.7,
                    top_p=1.0,
                    presence_penalty=0.0
                )
                answer = response.choices[0].message.content
                usage = {
                    'completion_tokens': response.usage.completion_tokens,
                    'prompt_tokens': response.usage.prompt_tokens,
                    'total_tokens': response.usage.total_tokens
                }
                answer = response.choices[0].message.content
                return answer
        except Exception as e:
            return f'An error occurred: {e}'
    
    def get_total_usage(self):
        total_usage = { 
            'completion_tokens': 0,
            'prompt_tokens': 0,
            'total_tokens': 0
        }
        for usage in self.usages:
            for key, value in usage.items():
                total_usage[key] += value
        return total_usage
        
    def clear_usage(self):
        self.usages = []



