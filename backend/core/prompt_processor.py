import language_tool_python

tool = language_tool_python.LanguageTool('en-US')

def prompt_grammer_cleaner(prompt):
    return tool.correct(prompt)