import json
import os
from src.compile_submission import compileFile

def RunSubimission(code, lenguage, problem, user):
    if(lenguage == "cpp"):
        response = compileFile(user, code,'cpp',"g++")
        if(response["status"] == 1):
            return 1, 0, 0
        file_path=response["exe_file_path"]
    elif(lenguage == 'c'):
        response = compileFile(user, code,'c',"gcc")
        if(response["status"] == 1):
            return 1, 0, 0
        file_path=response["exe_file_path"]
    elif(lenguage == "python"):
        response = compileFile(user, code, "py", "python3")
        file_path = response["exe_file_path"]
    else:
        return 5, 0, 0
    
    current_path = os.getcwd()
    problem_path = os.path.join(current_path, "problems", problem)
    #pass
    tle_path = os.path.join(problem_path,"limits.json")
    with open(tle_path, 'r', encoding="utf-8") as file:
        data = json.load(file)
    
    if not "time" in data:
        data["time"] = 1
    if not "number_of_repetitions" in data:
        data["number_of_repetitions"] = 10
    if not "memory_limit_MB" in data:
        data["memory_limit_MB"] = 1024
    if not "output_limit_KB" in data:
        data["output_limit_KB"] = 1024

    if lenguage == "python":
        data["time"]= int(data["time"])+2
    return Run(
        file_path,
        os.path.join(current_path, "problems", problem, "inputs",),
        os.path.join(current_path, "problems", problem, "outputs",),
        int(data["time"]),
        int(data["number_of_repetitions"]),
        int(data["memory_limit_MB"]),
        int(data["output_limit_KB"]),
        user
    )
#run.o or run.py

def Run(file_path,
        input_path, 
        output_path,
        time_limit,
        number_of_repetitions,
        memory_limit_MB,
        output_limit_KB,
        username
    ):
    
    import os

    def sort_key(name):
        base = name.split(".")[0]
        return (0, int(base)) if base.isdigit() else (1, name)

    cases = sorted(
        (f for f in os.listdir(input_path)
         if os.path.isfile(os.path.join(input_path, f))),
        key=sort_key,
    )
    total_cases = len(cases)

    if os.name == 'nt':
        from src.compareWin import run_with_limits_windows
        runner = run_with_limits_windows
    elif os.name == 'posix':
        from src.compareLin import run_with_limits_linux
        runner = run_with_limits_linux
    else:
        return 4, 0, total_cases

    for index, f in enumerate(cases, start=1):
        status = runner(
            executable=file_path,
            input_file=os.path.join(input_path, f),
            output_file=os.path.join(output_path, f),
            timelimit=time_limit,
            number_of_repetitions=number_of_repetitions,
            memory_limit_MB=memory_limit_MB,
            output_limit_KB=output_limit_KB,
            username=username
        )
        if status != 0:
            return status, index, total_cases

    return 0, total_cases, total_cases





if (__name__=="__main__"):
    pass