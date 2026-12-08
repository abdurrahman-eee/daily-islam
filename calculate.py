"""Calculate the sum and average of the integers from 1 through 100."""

numbers = range(1, 101)
total = sum(numbers)
average = total / len(numbers)

print(f"Sum of 1 through 100 = {total:,}")
print(f"Average = {average:g}")
