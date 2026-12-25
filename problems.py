PROBLEMS = {
    "two_sum": [
        ("basic", [[2, 7, 11, 15], 9], [0, 1]),
        ("edge: duplicates", [[3, 3], 6], [0, 1]),
        ("edge: negatives", [[-3, 4, 3, 90], 0], [0, 2]),
        ("speed", [list(range(20000)), 39997], [19998, 19999]),
    ],
    "valid_parentheses": [
        ("basic", ["()[]{}"], True),
        ("mismatch", ["(]"], False),
        ("edge: empty", [""], True),
        ("edge: unclosed", ["("], False),
        ("speed", ["(" * 50000 + ")" * 50000], True),
    ],
    "length_of_longest_substring": [
        ("basic", ["abcabcbb"], 3),
        ("edge: empty", [""], 0),
        ("edge: repeat behind", ["abba"], 2),
        ("speed", ["".join(map(chr, range(256, 20256)))], 20000),
    ],
    "merge_intervals": [
        ("basic", [[[1, 3], [2, 6], [8, 10]]], [[1, 6], [8, 10]]),
        ("edge: unsorted", [[[8, 10], [2, 6], [1, 3]]], [[1, 6], [8, 10]]),
        ("edge: touching", [[[1, 4], [4, 5]]], [[1, 5]]),
        ("edge: nested", [[[1, 10], [2, 3]]], [[1, 10]]),
        ("edge: empty", [[]], []),
    ],
      "parking_fee": [
        ("basic", [61], 400),
        ("edge: free limit", [30], 0),
        ("edge: just over", [31], 200),
        ("edge: daily cap", [600], 1000),
        ("edge: second day", [1441], 1200),
    ],
}