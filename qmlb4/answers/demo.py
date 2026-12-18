"""Handwritten demo material awaiting user review; not dataset or gold annotations."""
QUESTION = "Choose a sorting algorithm for a nearly sorted array and justify your choice."
ANSWERS = (
    "Insertion sort.",
    "I would choose insertion sort because it is simple and sorts in place.",
    "I would choose insertion sort. In a nearly sorted array, most elements are already close to their final positions. "
    "Insertion sort inserts each element into the sorted prefix, so only a few comparisons and shifts are usually needed. "
    "Its work is related to the number of inversions; with few inversions it approaches linear time. "
    "This connects the input's existing order to low adjustment cost, which justifies the choice, although heavily misplaced elements can still increase the work."
)
