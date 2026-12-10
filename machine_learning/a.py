import os

import matplotlib.pyplot as plt
import numpy as np
from numpy.typing import NDArray

# This is code from Dr. Chris Archibald for
# the Machine Learning Programming Assignment
# in CS 470 at BYU

# `NDArray[np.float64]` is numpy's annotation for "a numpy array of floats".
# Numpy's type system cannot express *shapes*, so every function/dataset below
# documents its shape as (rows, columns) in the docstring instead.
FloatArray = NDArray[np.float64]


def JCost(X: FloatArray, theta: FloatArray, y: FloatArray) -> FloatArray:
    """
    Computes the least squares objective value for parameters theta

    Parameters
    ----------
    X : FloatArray, shape (m, n)
        Design matrix, one row per training example. Column 0 must be all 1s
        (the intercept / bias term); column j > 0 holds feature j.
    theta : FloatArray, shape (n, 1)
        Model parameters (one weight per column of X).
    y : FloatArray, shape (m, 1)
        True target value for each training example. This must stay a *column*
        vector: a plain (m,) array would broadcast (m, 1) - (m,) into an
        (m, m) matrix and silently compute the wrong cost.

    Returns
    -------
    FloatArray, shape (1, 1)
        The cost J(theta) = (1 / (2m)) * sum_i (h_theta(x^(i)) - y^(i)) ** 2,
        wrapped in a 1x1 array because it falls out of a matrix product. Use
        `cost.item()` or `cost[0, 0]` to get a plain Python float; numpy 2.5
        refuses to convert a 1x1 array to a scalar implicitly.
    """
    m = float(X.shape[0])  # Shape returns an int
    A = np.dot(X, theta) - y
    return (1 / (2 * m)) * np.dot(A.T, A)


def find_optimal_theta_normal(x: FloatArray, y: FloatArray) -> FloatArray:
    """
    Determines the optimal theta parameters in closed form

    Solves the normal equations theta = (x^T x)^-1 x^T y directly, with no
    iteration. Compare this result against what batch gradient descent finds.

    Parameters
    ----------
    x : FloatArray, shape (m, n)
        Design matrix; column 0 is the all-ones intercept column.
    y : FloatArray, shape (m, 1)
        True target values.

    Returns
    -------
    FloatArray, shape (n, 1)
        Optimal parameters, one per column of x.
    """
    xTx = np.dot(x.T, x)
    xTxi = np.linalg.inv(xTx)
    xTxixT = np.dot(xTxi, x.T)
    return np.dot(xTxixT, y)


def find_optimal_theta_bgd(x: FloatArray, y: FloatArray, alpha: float) -> FloatArray:
    """
    This function should use Batch Gradient Descent to find the
    optimal theta parameters, given data x and labels y
    YOU COMPLETE THIS FUNCTION

    Parameters
    ----------
    x : FloatArray, shape (m, n)
        Design matrix; column 0 is the all-ones intercept column, so for this
        dataset n == 2 and the ages live in x[:, 1].
    y : FloatArray, shape (m,)
        True target values, one per row of x. Reshaped to a column vector below
        (a *local* reshape: this function no longer mutates the caller's array).
    alpha : float
        Learning rate (step size) applied to every gradient descent update.

    Returns
    -------
    FloatArray, shape (n, 1)
        Learned parameters, one per column of x.
    """
    # Number of examples in the training set
    m: int = x.shape[0]

    # Initialize theta to 0 (`theta` is an (n, 1) column, i.e. (2, 1) here)
    # theta: FloatArray = np.zeros((x.shape[1], 1))

    # Reshape y to a column vector so that `x @ theta - y` stays (m, 1). With a
    # 1-D y it would broadcast into an (m, m) matrix and quietly give nonsense.
    y = y.reshape(m, 1)

    #
    # YOUR CODE HERE TO COMPUTE OPTIMAL THETA USING
    # BATCH GRADIENT DESCENT
    #

    # Convert from numpy stuff to normal python values
    rows_raw: list[list[float]] = x.tolist()  # [[1.0, 2.0658], ...]  one list per boy

    x_list: list[float] = [sublist[1] for sublist in rows_raw]
    y_list: list[float] = y.ravel().tolist()  # [0.7791, 0.9160, ...] one float per boy

    boys: list[tuple[float, float]] = list(zip(x_list, y_list, strict=False))

    theta_norm: list[float] = [0.0, 0.0]

    for _ in range(13000):
        total_b: float = 0.0
        total_m: float = 0.0
        for age, height in boys:
            curr_guess: float = theta_norm[1] * age + theta_norm[0]
            guess_error: float = curr_guess - height  # The actual height of the boy

            total_b += guess_error * 1.0  # x_0 is always 1
            total_m += guess_error * age

        avg_error_b: float = total_b / len(boys)
        avg_error_m: float = total_m / len(boys)

        theta_b_change_ammount: float = avg_error_b * alpha
        theta_m_change_ammount: float = avg_error_m * alpha

        theta_norm[0] -= theta_b_change_ammount
        theta_norm[1] -= theta_m_change_ammount

    return np.array([[theta_norm[0]], [theta_norm[1]]])


def linear_regression() -> None:
    """
    This is the main function for the programming assignment
    It loads the data, calls the functions to find the optimal
    theta parameters, and plots out the results.
    You only need to change this function to add in your
    predictions for the two specified ages (3.5 and 7)
    But please, read it through carefully to understand what is
    going on.
    """
    # Load the data for Task A
    x_file = "pa_ml_data" + os.path.sep + "ax.dat"
    y_file = "pa_ml_data" + os.path.sep + "ay.dat"
    # np.loadtxt flattens a single-column file, so both start out shape (m,):
    # x = the ages, y = the heights, m = 50 training examples.
    x = np.loadtxt(x_file)
    y = np.loadtxt(y_file)

    # Plot original data out
    plt.scatter(x, y)
    plt.xlabel("Age in years")
    plt.ylabel("Height in meters")
    plt.show()

    # Prepare the x data vector
    # Get the number of examples
    m: int = x.shape[0]

    # Reshape x and y to be column vectors. Everything below works on (m, 1)
    # columns; a 1-D y would also break JCost, because (m, 1) - (m,) broadcasts
    # into an (m, m) matrix instead of computing 50 residuals.
    if x.ndim == 1:
        x = x.reshape(m, 1)
    y = y.reshape(m, 1)

    # Augment data with column of ones
    # x is now the (m, 2) design matrix: x[:, 0] == 1 (intercept), x[:, 1] == age
    x = np.hstack([np.ones((m, 1)), x])

    # Run batch gradient descent to find the optimal theta
    theta: FloatArray = find_optimal_theta_bgd(x, y, 0.07)

    # Print out what the optimal theta is
    print("Optimal Theta (BGD): ", theta)

    # Plot out the linear model that you found
    plt.scatter(x[:, 1], y)
    plt.plot(x[:, 1], np.dot(x, theta))
    plt.legend(["Training Data", "Linear Regression"])
    plt.show()
    plt.close()

    # Use normal equations to find optimal theta
    # Compare this to what your BGD found
    theta_normal: FloatArray = find_optimal_theta_normal(x, y)
    print("Optimal Theta (Normal)", theta_normal)

    # Use theta to predict values for age 3.5 and 7
    # (annotated float on purpose: a prediction is a single number, so if you
    # index theta into an array here ty will point at it)
    pred3_5: float = 0  # TODO: MAKE PREDICTION USING THETA (a scalar height in meters)
    pred7: float = 0  # TODO: MAKE PREDICTION USING THETA (a scalar height in meters)

    pred3_5: float = (np.array([[1.0, 3.5]]) @ theta).item()
    pred7: float = (np.array([[1.0, 7.0]]) @ theta).item()

    print("Predicted Height for age 3.5: ", pred3_5)
    print("Predicted Height for age 7.0: ", pred7)

    # Display the J surface
    # Each axis is a range of candidate values for one parameter.
    # t0: (100,) candidate theta_0 values; t1: (100,) candidate theta_1 values.
    t0 = np.linspace(-3, 3, 100).reshape(-1, 1)
    t1 = np.linspace(-1, 1, 100).reshape(-1, 1)

    T0, T1 = np.meshgrid(t0, t1)

    # J_vals[i, j] will hold J(theta) for theta_0 = t0[i], theta_1 = t1[j]
    J_vals: FloatArray = np.zeros((len(t0), len(t1)))
    for i in range(len(t0)):
        for j in range(len(t1)):
            # Build one candidate theta as a (2, 1) column vector
            t = np.hstack([t0[i], t1[j]]).reshape(2, 1)
            # .item(): JCost returns a 1x1 array, and numpy 2.5 raises rather
            # than convert that into the scalar slot J_vals[i, j].
            J_vals[i, j] = JCost(x, t, y).item()

    J_vals = J_vals.T

    fig = plt.figure()
    ax = fig.add_subplot(111, projection="3d")
    ax.plot_surface(T0, T1, J_vals)
    print("Plotting 3D surface")
    plt.show()
    plt.close()


if __name__ == "__main__":
    linear_regression()
