import os
import mpire
import os
os.environ["OMP_NUM_THREADS"] = "1"
import time
import multiprocessing 
from mpire import WorkerPool
from pprint import pprint
import itertools
import shutil
import random
from multiprocessing import Manager
import os

def get_folders(root):
    return [dirpath for dirpath, _, _ in os.walk(root)]

def get_files(folder_path):
    files = [
        os.path.join(folder_path, f)
        for f in os.listdir(folder_path)
        if os.path.isfile(os.path.join(folder_path, f))
    ]
    return files

def get_search_results(shared_dict,files_path_list,search_query):
    for files_path in files_path_list:
        for search_q in search_query:
            if search_q in files_path:
                my_dict = {"search_q":search_query,"files_path":files_path}
                shared_dict[search_q] = shared_dict.get(search_q, []) + [files_path]
    return True

def file_search(shared_dict,files_path_list,search_queries):
    
    results = []
    
    for search_query in search_queries:
        my_dict = {}
        my_dict["files_path_list"] = files_path_list
        my_dict["search_query"] = search_query
        results.append(my_dict)
    
    num_cores = max(multiprocessing.cpu_count()//2,1)
    with WorkerPool(n_jobs=num_cores,shared_objects=shared_dict,daemon=False) as pool:
        results = pool.map(get_search_results, results, progress_bar = False)
    
    return True


def searches(main_folder_path, search_query, progress_bar):
    search_query = list(set(search_query))
    search_queries = []
    for i in range(0,len(search_query),1000):
        c = search_query[i:i+1000]
        search_queries.append(c)

    num_cores = max(multiprocessing.cpu_count()//2,1)

    results = []
    temp_results = get_folders(main_folder_path)
    for tmp_result in temp_results:
        my_dict = {
            "folder_path":tmp_result
        }
        results.append(my_dict)
    with WorkerPool(n_jobs=num_cores,daemon=False) as pool:
        results = pool.map(get_files, results, progress_bar = progress_bar)
        
    results2 = []
    for res in results:
        my_dict = {
            "files_path_list":res,
            "search_queries":search_queries
        }
        results2.append(my_dict)
    # print(search_queries)
    with Manager() as manager:
        shared_dict = manager.dict()
        with WorkerPool(n_jobs=num_cores,shared_objects=shared_dict,daemon=False) as pool:
            results = pool.map(file_search, results2, progress_bar = False)
            
        result_dict = dict(shared_dict)
        return {"search_queries":list(search_query),"results":result_dict}


# if __name__ == "__main__":
#     main_folder_path = r"C:\\Users\\gprak\\Downloads"
#     search_query = [f"test_{i}" for i in range(2000)]
#     progress_bar = False
#     results = searches(main_folder_path, search_query, progress_bar)
#     pprint(results["search_queries"])
