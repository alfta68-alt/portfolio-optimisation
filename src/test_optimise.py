"""Offline checks. Run from any directory with python src/test_optimise.py."""
import ast
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize

# Exercise the functions stored in the actual notebook without its live-data cell.
notebook = json.loads(Path(__file__).with_name('optimise.ipynb').read_text())
namespace = {}
for cell in notebook['cells']:
    if cell['cell_type'] != 'code':
        continue
    source = ''.join(cell['source'])
    nodes = ast.parse(source).body
    if nodes and all(isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef)) for node in nodes):
        exec(compile(source, 'optimise.ipynb', 'exec'), namespace)
optimise = namespace['optimise_portfolio']
check_kkt = namespace['check_kkt']

cov = np.eye(3) * .04
result = optimise(['A','B','C'], .025, [.12,.08,.02], cov, True)
np.testing.assert_allclose(result['weights'].ravel(), [.75,.25,0], atol=1e-8)
assert result['kkt']['passed']
assert not check_kkt([.75,.25,0], [.12,.08,.10], cov, .025, 1, .06)['passed']
assert 'long_only' in check_kkt([1.1,-.1,0], [.12,.08,.02], cov, .1, 1, .06)['failed']
assert 'budget' in check_kkt([.7,.25,0], [.12,.08,.02], cov, .025, 1, .06)['failed']
assert 'risk_cap' in check_kkt([1,0,0], [.12,.08,.02], cov, .025, 0, .12)['failed']
assert 'risk_multiplier' in check_kkt([.75,.25,0], [.12,.08,.02], cov, .025, -1, .06)['failed']
assert 'risk_complementarity' in check_kkt([.75,.25,0], [.12,.08,.02], cov, .03, 1, .06)['failed']
assert check_kkt([1,0,0], [.12,.08,.02], cov, .05, 0, .12)['passed']
print('KKT and known three-asset solution passed')

# Exercise original data helpers through the normal entry point.
import sys
import types
calls = []
def fake_get_data(tickers):
    calls.append("get_data")
    return pd.DataFrame({"Arith mean (yearly) %": [12,8,2]}, index=tickers)
def fake_build_price_table(tickers):
    calls.append("build_price_table")
    return pd.DataFrame(columns=tickers)
def fake_covariance(prices, method):
    return pd.DataFrame(cov, index=prices.columns, columns=prices.columns)
sys.modules['getData'] = types.SimpleNamespace(get_data=fake_get_data, covariance_matrix=fake_covariance)
sys.modules['monte_carlo'] = types.SimpleNamespace(build_price_table=fake_build_price_table)
tickers = ['A','B','C']
result = optimise(tickers, .025, return_details=True)
np.testing.assert_allclose(result['weights'].ravel(), [.75,.25,0], atol=1e-8)
assert calls == ['get_data', 'build_price_table']
assert tickers == ['A','B','C']
print('Original data-helper entry point and preserved ticker order passed')

rng = np.random.default_rng(42)
maximum_difference = 0
backtracking_examples = 0
for size in [1,2,3,9]:
    for trial in range(15):
        matrix = rng.normal(size=(size,size))
        covariance = matrix @ matrix.T * .01 + .01*np.eye(size)
        means = rng.uniform(-.1,.3,size)
        cap = float(np.ones(size) @ covariance @ np.ones(size)/size**2 + .005)
        result = optimise([str(i) for i in range(size)], cap, means, covariance, True)
        reference = minimize(lambda w: -means @ w, np.ones(size)/size,
            jac=lambda w: -means, bounds=[(0,1)]*size,
            constraints=[{'type':'eq', 'fun':lambda w:w.sum()-1, 'jac':lambda w:np.ones(size)},
                         {'type':'ineq','fun':lambda w:cap-w@covariance@w,
                          'jac':lambda w:-2*covariance@w}],
            method='SLSQP', options={'ftol':1e-10,'maxiter':2000})
        assert reference.success, reference.message
        difference = abs(result['expected_return'] + reference.fun)
        maximum_difference = max(maximum_difference, difference)
        assert difference < 1e-6
        visited = [node['active_indices'] for node in result['search_history']]
        assert len(visited) == len(set(visited))
        if any(node['status'] == 'kkt_failed' for node in result['search_history']):
            backtracking_examples += 1
print(f'60 independent SLSQP comparisons passed; maximum return difference {maximum_difference:.3g}')
print(f'{backtracking_examples} random cases exercised failed KKT branches')

# Fixed regression where a feasible branch fails KKT and DFS must backtrack.
backtracking_case = {'mu': [0.08691707310634963, 0.11257932763943361, 0.07276419146125847, 0.11548112110658806, -0.10997458607947738], 'cov': [[0.031004949846821662, 0.002210452691174019, 0.00525409857092463, 0.004083131562166309, -0.016269269608385525], [0.002210452691174019, 0.07314553006404549, 0.03307888454165914, 0.05072988822173641, -0.013501272557729182], [0.00525409857092463, 0.03307888454165914, 0.01828576267360207, 0.015857268960609277, -0.009800048741112158], [0.004083131562166309, 0.05072988822173641, 0.015857268960609277, 0.0889635835988069, 0.01888867244524337], [-0.016269269608385525, -0.013501272557729182, -0.009800048741112158, 0.01888867244524337, 0.035950868259786585]], 'cap': 0.02017435337990257}
result = optimise([str(i) for i in range(5)], backtracking_case["cap"], backtracking_case["mu"], backtracking_case["cov"], True)
assert result["certificate"] == "dfs_kkt"
assert any(node["status"] == "kkt_failed" for node in result["search_history"])
assert result["kkt"]["passed"]
print("Fixed failed-KKT backtracking regression passed")

print('ALL CHECKS PASSED')
