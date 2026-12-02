from concurrent.futures import ThreadPoolExecutor

from fakes import FakeClock

from cv_assistant.rate_limit import RateLimiter


def test_given_a_visitor_within_the_limit_when_they_ask_then_every_request_is_allowed():
    # Given
    limiter = RateLimiter(max_requests=3, window_seconds=3600, clock=FakeClock())

    # When
    results = [limiter.allow("1.1.1.1") for _ in range(3)]

    # Then
    assert results == [True, True, True]


def test_given_a_visitor_who_reached_the_limit_when_they_ask_again_then_the_request_is_denied():
    # Given
    limiter = RateLimiter(max_requests=2, window_seconds=3600, clock=FakeClock())
    limiter.allow("1.1.1.1")
    limiter.allow("1.1.1.1")

    # When
    allowed = limiter.allow("1.1.1.1")

    # Then
    assert allowed is False


def test_given_a_visitor_who_reached_the_limit_when_the_window_has_passed_then_they_can_ask_again():
    # Given
    clock = FakeClock()
    limiter = RateLimiter(max_requests=1, window_seconds=3600, clock=clock)
    limiter.allow("1.1.1.1")

    # When
    clock.advance(3601)
    allowed = limiter.allow("1.1.1.1")

    # Then
    assert allowed is True


def test_given_one_visitor_reached_the_limit_when_another_visitor_asks_then_they_are_not_affected():
    # Given
    limiter = RateLimiter(max_requests=1, window_seconds=3600, clock=FakeClock())
    limiter.allow("1.1.1.1")

    # When
    allowed = limiter.allow("2.2.2.2")

    # Then
    assert allowed is True


def test_given_visitors_whose_window_has_passed_when_someone_new_asks_then_the_old_ones_are_forgotten():
    # Given: two visitors who asked more than an hour ago
    clock = FakeClock()
    limiter = RateLimiter(max_requests=1, window_seconds=3600, clock=clock)
    limiter.allow("1.1.1.1")
    limiter.allow("2.2.2.2")

    # When
    clock.advance(3601)
    limiter.allow("3.3.3.3")

    # Then: only the new visitor is kept in memory
    assert limiter.tracked_visitors() == 1


def test_given_many_simultaneous_requests_from_one_visitor_when_they_arrive_then_only_the_limit_gets_through():
    # Given
    limiter = RateLimiter(max_requests=5, window_seconds=3600, clock=FakeClock())

    # When: 50 requests at the same time, in parallel threads
    with ThreadPoolExecutor(max_workers=50) as pool:
        results = list(pool.map(lambda _: limiter.allow("1.1.1.1"), range(50)))

    # Then
    assert results.count(True) == 5
