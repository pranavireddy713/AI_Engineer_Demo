import time
import random


def retry_with_backoff(function, max_retries=5):

    for attempt in range(max_retries):

        try:
            return function()

        except Exception as error:

            if attempt == max_retries - 1:
                raise error

            delay = (2 ** attempt) + random.uniform(0, 1)

            print(
                f"Request failed. Retrying in {delay:.2f} seconds..."
            )

            time.sleep(delay)


if __name__ == "__main__":

    attempts = 0

    def test_request():

        global attempts

        attempts += 1

        print("Attempt:", attempts)

        if attempts < 3:
            raise Exception("429 Too Many Requests")

        return "SUCCESS"


    result = retry_with_backoff(test_request)

    print("Final result:", result)