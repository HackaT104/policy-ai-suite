def coverage_to_chart_data(coverage: dict):
    labels = list(coverage.keys())
    values = [coverage[k] for k in labels]
    return labels, values
