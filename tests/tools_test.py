import ollama

MODEL = "granite3.2:2b"

def add(a: float, b: float) -> float:
	if isinstance(a, str):
		a = float(a)
	if isinstance(b, str):
		b = float(b)
	return a + b

available_functions = {
    'Add two numbers': add
}

ollama_tools = [
    {
        'type': 'function',
        'function': {
            'name': 'Add two numbers',
            'description': 'This tool adds two numbers together.',
            'parameters': {
                'type': 'object',
				'properties': {
					'a': {
						'type': 'number',
						'description': 'First number to add',
					},
					'b': {
						'type': 'number',
						'description': 'Second number to add',
					},
				},
				'required': ['a', 'b'],
			},
		},
	}
]

user_input = "How much is 2 + 2?"
print(user_input)

messages = [
    {'role': 'user', 'content': user_input}
]

response: ollama.ChatResponse = ollama.chat(
    model=MODEL,
    messages=messages,
    tools=ollama_tools
)

output = []

if response.message.tool_calls:

    # There may be multiple tool calls in the response
    for tool_call in response.message.tool_calls:

        # Ensure the function is available, and then call it
        if function_to_call := available_functions.get(tool_call.function.name):
            print('Calling tool: ', tool_call.function.name,
                  ' \n with arguments: ', tool_call.function.arguments)
            tool_res = function_to_call(**tool_call.function.arguments)

            print(" Tool response is " + str(tool_res))

            if (str(tool_res) != "None"):
                output.append(str(tool_res))
                print(tool_call.function.name, ' has output: ', output)
        else:
            print('Could not find ', tool_call.function.name)

else:

    # the model wasn't able to pick the correct tool from the prompt
    print('No tool calls returned from model')
