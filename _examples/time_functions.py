from math import dist
from random import randint
from timeit import default_timer as timer
import matplotlib.pyplot as plt


def bruteForceMultipleDist(P, n):
    min_val = float('inf')
    for i in range(n):
        for j in range(i + 1, n):
            if dist(P[i], P[j]) < min_val:
                min_val = dist(P[i], P[j])

    return min_val


def bruteForceDistVar(P, n):
    min_val = float('inf')
    for i in range(n):
        for j in range(i + 1, n):
            distance = dist(P[i], P[j])
            if distance  < min_val:
                min_val = distance

    return min_val


def bruteForceOneLiner(P, n):
    min_val = float('inf')
    for i in range(n):
        for j in range(i + 1, n):
            distance = dist(P[i], P[j])
            min_val = distance if distance < min_val else min_val

    return min_val


def randomPoints(n, maxi=50):
    return [[randint(0, maxi), randint(0, maxi)] for i in range(n)]


def time_function(f, npoints):
    points = randomPoints(npoints)

    start = timer()
    min_dist = f(points, len(points))
    end = timer()

    print(f"Function {f.__name__} took {end - start} seconds ({npoints} points)")
    return end - start


def main():
    functions = [bruteForceMultipleDist, bruteForceDistVar, bruteForceOneLiner]
    npoints = list(range(100, 5000, 100))

    for fn_to_test in functions:
        time = [time_function(fn_to_test, p) for p in npoints]
        plt.plot(npoints, time, label=fn_to_test.__name__)

    plt.ylabel('Time (seconds)')
    plt.xlabel("Number of points")
    plt.legend()
    plt.show()


main()
