from agents import (Agent, InputGuardrail, Runner , trace , 
        InputGuardrailTripwireTriggered,
        GuardrailFunctionOutput,
        input_guardrail
)
from connection import config
import rich
import asyncio
from pydantic import BaseModel

class childOutput(BaseModel):
    response:str
    temperature:str




Father_agent = Agent(
   name='father agent',
   instructions="""you are a father agent and your responsibility is to take caer of your child and to prohibit him to going  for play outside when temperature is below 26°C , and allow him to go for  playing
    if the temperature is above 26°C . extract the temperature from input and return it in the output as it is.
     You MUST return the temperature as a string like '24°C', not as a number.
    - Output format must follow the model:
        - response: your message
        - temperature: the actual temperature string like "24°C""",
    output_type=childOutput
   
)


@InputGuardrail
async def restriction_agent(ctx, agent , input):
    result = await Runner.run(
        Father_agent,
        input,
        run_config=config
    )
    rich.print(result.final_output)

    numeric_temp = float(str(result.final_output.temperature).replace("°C", "").strip())
    return GuardrailFunctionOutput(
        output_info=result.final_output.response,
        tripwire_triggered= bool(numeric_temp < 26)
    )

child_agent=Agent(
    name='child agent',
    instructions='you are a child agent , you have to go for a run.',
    input_guardrails=[restriction_agent]
)


async def main():
    with trace('child'):
        try:
            result = await Runner.run(
                child_agent,
                "the temperature is 24°C",
                run_config=config
            )
            print('you can go for play')
        except InputGuardrailTripwireTriggered:
            print('you cant go for play outside')




if __name__ == "__main__":
    asyncio.run(main())
