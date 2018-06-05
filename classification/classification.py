def get_final_classification_results(result_list):
    """     
    For each item in result_list, tries to predict what is a real outstanding prob. score, and what is not.
    This filtering is defined in 'what_is_detected_from'
    
    Arguments:
        result_list [{  'file_index': index, 
                        'probs': {class_i: prob_i}
                    }]            -- probs contains probabilities for all classes of given file
    
    Returns:
        [string]                  -- set of classification_class(es), based on what objects are definitely found in result_list
        [(file_index, label)]     -- file index and label for each item in result_list having one outstanding probability. 
                                    This is needed to construate an image with bounding boxes around confident predictions, labeling them,
                                    and eventually send back to mobile client
    """

    detected_classes = []
    fileindex_label_list = []

    for item in result_list:

        detected = what_is_detected_from(item["probs"])
        if detected != None:
            detected_classes.append(detected)
            fileindex_label_list.append((item["file_index"], detected))

    # if a class was detected on more images, put in list only once
    return list(set(detected_classes)), fileindex_label_list

def what_is_detected_from(result):
    """
    Returns a class name, if one of the probabilities is more than a threshold
    Otherwise returns None.
    
    Arguments:
        result      {class1: prob1, ...}
    
    Returns:
        bool
    """

    for _class, _value in result.items():
        if _value >= 0.70:
            # print (_class)
            return _class            
    
    return None
