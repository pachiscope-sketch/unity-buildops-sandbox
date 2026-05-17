PYTHON ?= python
PLATFORM ?= Android
BUILD_PROFILE ?= Development
MOCK_RESULT ?= success

.PHONY: test parse-success parse-android-error mock-build mock-failed-build notify-dry-run clean

test:
	$(PYTHON) -m pytest tests

parse-success:
	$(PYTHON) ci/scripts/parse_unity_build_log.py ci/sample-logs/success.log

parse-android-error:
	$(PYTHON) ci/scripts/parse_unity_build_log.py ci/sample-logs/android-gradle-error.log

mock-build:
	bash ci/scripts/mock_unity_build.sh $(PLATFORM) $(BUILD_PROFILE) $(MOCK_RESULT)

mock-failed-build:
	bash ci/scripts/mock_unity_build.sh Android Development android_gradle_error

notify-dry-run:
	$(PYTHON) ci/scripts/notify_slack.py --result-json build/logs/build-result.json --dry-run

clean:
	rm -rf build artifacts .pytest_cache
