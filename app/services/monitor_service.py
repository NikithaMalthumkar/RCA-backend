class MonitorService:

    def get_logs(
        self,
        resource_type,
        resource_name=None,
        resource_group=None,
        subscription_id=None,
        region=None,
        time_window=None,
    ):
        print("========== MONITOR SERVICE ==========")
        print(f"Resource Type   : {resource_type}")
        print(f"Resource Name   : {resource_name}")
        print(f"Resource Group  : {resource_group}")
        print(f"Subscription    : {subscription_id}")
        print(f"Region          : {region}")
        print(f"Time Window     : {time_window}")

        return [
            "HTTP 500 detected",
            "Backend timeout",
            "Retry policy exhausted",
        ]