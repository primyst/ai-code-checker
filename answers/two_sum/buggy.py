def two_sum(nums, target):
    for i, x in enumerate(nums):
        if target - x in nums:
            return [i, nums.index(target - x)]