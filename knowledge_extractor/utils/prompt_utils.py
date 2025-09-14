from langchain_core.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
    FewShotChatMessagePromptTemplate
)

class PromptUtils:

    @staticmethod
    async def generate_few_short_prompt(examples):
        example_prompt = ChatPromptTemplate.from_messages(
            [
                ("human", "{input}"),
                ("ai", "{output}"),
            ]
        )
        few_shot_prompt = FewShotChatMessagePromptTemplate(
            example_prompt=example_prompt,
            examples=examples,
        )
        return few_shot_prompt
    


    async def generate_prompt(self, system_template, human_template, input_variables, examples=None, multimodal=False, input_type="text"):
        system_message = SystemMessagePromptTemplate.from_template(system_template)
        human_message = HumanMessagePromptTemplate.from_template(human_template)

        if examples:
            few_shot_prompt = await self.generate_few_short_prompt(examples)
            final_prompt = ChatPromptTemplate(
                messages=[system_message, few_shot_prompt, human_message],
                input_variables=input_variables
            )
        else:
            final_prompt = ChatPromptTemplate(
                messages=[system_message, human_message],
                input_variables=input_variables
            )
        

        return final_prompt