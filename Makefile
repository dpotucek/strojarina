# DaPTools wheel management.
#
# The application itself is run via Docker Compose:
#   production:  docker compose up -d --build
#   dev / tests: docker compose -f docker-compose.dev.yml ...
#
# Note: the wheel version in ./wheels must match ARG DAPTOOLS_VERSION
# in the Dockerfile (pinned, no globs). Bump both together.

.PHONY: build-deps update-daptools clean-wheels

# Build DaPTools wheel and copy it into ./wheels
build-deps:
	cd ../DaPTools && poetry build
	rm -f wheels/daptools-*.whl
	cp $$(ls ../DaPTools/dist/daptools-*.whl | sort -V | tail -1) wheels/
	@echo "Wheel copied to ./wheels - remember to update ARG DAPTOOLS_VERSION in the Dockerfile if the version changed."

# Build the wheel and rebuild the production image
update-daptools: build-deps
	docker compose build

# Remove stale wheels (does NOT touch images)
clean-wheels:
	rm -f wheels/*.whl
