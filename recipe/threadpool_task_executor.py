from threading import Thread
from concurrent.futures import ThreadPoolExecutor, as_completed

results = [None] * 100

def execute_paralell(function, input_list, workers = 20):
    """
    extractor
            - the function to be executed by a thread
            - extracts recipe data into json object, from a DOM element
    input_list
            - list of recipes, as DOM elements
    """
    count = len(input_list)
    result_list = [None] * count

    with ThreadPoolExecutor(max_workers = workers) as executor:
        executor_nodes = [executor.submit(function, result_list, i, input_list[i]) for i in range(count)]
        
        # for node in as_completed(executor_nodes):
        #     print(node.result())
    # ================================
    # Alternative, EXTRA slow solution
    # ================================
    # for i in range(count):
    #     function(result_list, i, input_list[i])

    return result_list

# def executor_func(results, index, param):
#     # results[index] = param * param
#     # s = random.randint(1, 10)
#     # time.sleep(s)
#     # results[index] = index
#     # return (index)