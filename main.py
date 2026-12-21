# (c) Jonah G. Ascoli, 2024

from pyweb import pydom
import pyodide_js
import time

async def calculateSets(event):   
    # Display loading message while calculation is in progress
    pydom["div#result"].html = "Loading..."
    
    # Load sympy package for prime number check
    await pyodide_js.loadPackage('sympy')
    import sympy
    
    # Make sure all user inputs are integers
    if not pydom["input#numElements"].value[0].isdigit():
        pydom["div#result"].html = "Please enter a valid number of elements"
        return
    if not pydom["input#setSize"].value[0].isdigit():
        pydom["div#result"].html = "Please enter a valid size for the sets"
        return
    if not pydom["input#allowedOverlap"].value[0].isdigit():
        pydom["div#result"].html = "Please enter a valid allowed overlap"
        return

    n = int(pydom["input#numElements"].value[0])
    k = int(pydom["input#setSize"].value[0])
    t = int(pydom["input#allowedOverlap"].value[0])
    p = int(n/k)
    # Find smallest prime p that's greater than or equal to k
    while not sympy.isprime(p):
        p -= 1

    # Check for invalid input combinations
    if p<k:
        pydom["div#result"].html = "There must be a prime number greater than the size of sets such that the prime number*size of sets <= number of elements."
        return
    if t >= k:
        pydom["div#result"].html = "The allowed overlap must be less than the size of the sets"
        return

    # Calculate sets
    sets = await getSets(n, k, t, p)

    # Convert sets to numeric representation
    for set in sets:
        for i in range(len(set)):
            set[i] = set[i][0] * p + set[i][1]

    # Display results
        # The "loading..." part is a placeholder before the validity check is done
    pydom["div#result"].html = f"""
        Number of sets found: {len(sets)} --- 
        Set validity: loading... ---
        Sets found: {sets}
    """

    # Check set validity if requested by the user
    if pydom["input#checkSets"].value[0].lower() == "y":
        overlap = isValid(sets, t)
        if overlap:
            valid = f"No - these two sets overlap: {overlap[1]}, {overlap[2]}"
        else:
            valid = "Yes"
    else:
        valid = "Maybe"

    # Update result with final set validity
    pydom["div#result"].html = f"""
        Number of sets found: {len(sets)} --- 
        Set validity: {valid} --- 
        Sets found: {sets}
    """

async def getSets(n: int, k: int, t: int, p: int) -> list:
    # Load numpy package for numerical operations (specifically, prod)
    await pyodide_js.loadPackage('numpy')
    import numpy

    # Define polynomial function
    polynomial = lambda x, i: numpy.prod(
        [(x - j) / (i - j) for j in range(t + 1) if j != i]
    )

    # Function to find polynomial value given a 
    # polynomial (through the y values) and an x value
    def findValueOfPolynomial(x, yVals):
        return sum([
            yVals[i] * polynomial(x, i) for i in range(t + 1)
        ]) % p

    # Generate all possible sets
    allSets = []

    # Initialize y values
    yVals = [0 for i in range(t + 1)]
    yVals[0] = -1

    # Function to increment y values
    def increment_y(yVals):
        for i in range(len(yVals)):
            if yVals[i] < p - 1:
                yVals[i] += 1
                return True
            yVals[i] = 0
        return False

    # Generate sets based on every combination of y values
    while(increment_y(yVals)):
        currSet = []
        for x in range(k):
            currSet.append((x, int(findValueOfPolynomial(x, yVals))))
        allSets.append(currSet)

    # Generate vertical sets
    for x in range(k):
        allSets.append([(x, i) for i in range(k)])

    return allSets

def isValid(sets, t):
    # Check for overlapping sets
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            list1 = sets[i]
            list2 = sets[j]

            # Calculate overlap
            overlap = set(list1) & set(list2)

            if len(overlap) > t:
                return True, list1, list2, overlap

    return False
