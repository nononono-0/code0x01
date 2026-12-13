def run():
    out = {}
    # defaults that drive indexing
    cdo = call('get_default_object', blueprint=BP)['returnValue'] if False else None
    return {'skip': 1}
