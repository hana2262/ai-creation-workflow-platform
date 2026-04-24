class BaseProviderAdapter:
    """Reserved provider interface."""

    def build_payload(self, *_args, **_kwargs):
        raise NotImplementedError

    def submit_task(self, *_args, **_kwargs):
        raise NotImplementedError

    def query_status(self, *_args, **_kwargs):
        raise NotImplementedError

    def normalize_result(self, *_args, **_kwargs):
        raise NotImplementedError
