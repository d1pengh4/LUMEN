"""Keep route-search outcomes separate from infrastructure failures."""


def check_route(finder, smiles):
    result = {'smiles': smiles, 'status': 'error', 'solved': None,
              'steps': None, 'error': ''}
    try:
        finder.target_smiles = smiles
        finder.tree_search()
        finder.build_routes()
        stats = finder.extract_statistics()
        flag = stats['is_solved']
        if flag not in (True, False, 0, 1):
            raise ValueError("Invalid is_solved flag from route search")
        solved = bool(flag)
        result.update(status='solved' if solved else 'not_found', solved=int(solved),
                      steps=stats.get('number_of_steps'))
    except TimeoutError as exc:
        result.update(status='timeout', error=str(exc))
    except Exception as exc:
        result['error'] = f'{type(exc).__name__}: {exc}'
    return result
