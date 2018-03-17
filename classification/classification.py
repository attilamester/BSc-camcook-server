def get_final_classification_results(result_list):
    """
    Gets a list of type: [ {file, probs}], where probs contains probabilities for all classes of given file
    Returns:
        - a list of type [classification_class], based on what objects are definitely found in result_list.
        - a list of type [file_url, class], for each item in result_list having one outstanding probability.
          This is needed to construate an image with bounding boxes around confident predictions, labeling them,
          and eventually send back to mobile client
     
    For each item in result_list, tries to predict what is a real outstanding prob. score, and what is not.
    This filtering is defined in 'what_is_detected_from'
    """

    detected_classes = []
    bounding_boxes = []

    for item in result_list:

        detected = what_is_detected_from(item["probs"])
        if detected != None:
            detected_classes.append(detected)
            bounding_boxes.append((item["file"], detected))

    # if a class was detected on more images, put in list only once
    return list(set(detected_classes)), bounding_boxes

def what_is_detected_from(result):
    """
    result:
        {
            class1: prob1,
            ...
        }
    Returns a class name, if one of the probabilities is more than 0.5
    Otherwise return None
    """
    for _class, _value in result.items():
        if _value >= 0.65:
            return _class
    
    return None
