import random
import logging
from scrapy.downloadermiddlewares.useragent import UserAgentMiddleware

log = logging.getLogger(__name__)

class RotateUserAgentMiddleware(UserAgentMiddleware):
    def __init__(self, ua_list):
        self.ua_list = ua_list

    @classmethod
    def from_crawler(cls, crawler):
        return cls(crawler.settings.getlist('USER_AGENT_POOL'))

    def process_request(self, request, spider):
        request.headers.setdefault(
            b'User-Agent', random.choice(self.ua_list).encode()
        )
        request.headers.setdefault(b'Accept-Language', b'en-US,en;q=0.9')


class BlockedResponseMiddleware:
    def process_response(self, request, response, spider):
        if response.status in (403, 429) or b'captcha' in response.body.lower():
            log.warning(f'Blocked ({response.status}) – retrying {request.url}')
            # If you have a proxy, set request.meta['proxy'] here
            request.dont_filter = True
            return request
        return response
