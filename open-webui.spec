%undefine _debugsource_packages
# msal_extensions optionally imports gi.repository.Secret. Open WebUI does not.
%global __requires_exclude ^typelib\\(Secret\\)

# Slim runtime of Open WebUI. Cooker has no network, so the two extra
# archives are built on a packager machine and stored with abb store.
#
# Frontend (do not ship node_modules or prebuilt wasm):
#   npm ci --offline=false --ignore-scripts --engine-strict=false
#   Drop the onnxruntime-web and pdfjs-dist wasm copies from vite.config.ts
#   and set build.sourcemap false. Then, with APP_BUILD_HASH set to the
#   tag commit and APP_BUILD_CHANNEL=main:
#   node --max-old-space-size=12288 node_modules/vite/bin/vite.js build
#   find build -name '*.wasm' -delete
#   tar -C build -cJf open-webui-VERSION-frontend.tar.xz .
# Pyodide, Kokoro, ONNX, sql.js, encrypted-channel wasm and three.js
# draco/basis are left out. They are prebuilt and were not rebuilt here.
#
# Python sdists: exact pins from backend/requirements-slim.lock that are
# not already a python dist provide in cooker main. bidict is vendored too:
# python-socketio imports it, and python-bidict is only in the extra repository.
# psycopg 3.3.4 is in cooker main, so it is no longer vendored.
# cargo vendor --locked inside the pycrdt and uuid-utils sdists before
# packing. pydantic-monty-client and pydantic-monty-runtime publish a
# full-workspace Cargo.lock that does not match the trimmed sdist, so
# cargo vendor refreshes that lock (unused crates dropped, no version
# bumps) and the vendor directory is packed with it. The runtime sdist
# builds the monty worker; the package installs it under libexec and
# points MONTY_BIN at it. Cooker's maturin 1.13 already builds that bin
# binding; pip is not asked to check the upstream maturin>=1.14.1 pin.
# Do not vendor psycopg-binary, psycopg2-binary, pywin32, win32-setctime,
# httpx2-jsfetch or brotlicffi (system python-brotli covers brotli).
# rank-bm25's sdist is patched during prep; the copy in the archive stays
# pristine. google-re2 declares Requires-Python ~=3.9; the build passes
# --ignore-requires-python and compiles the extension against the system
# libre2. icalendar needs hatch-vcs at build time.

Name:		open-webui
Version:	0.14.0
Release:	1
Summary:	Web interface for Ollama and OpenAI-compatible APIs
License:	LicenseRef-Open-WebUI
Group:		Applications/Internet
URL:		https://github.com/open-webui/open-webui
Source0:	https://github.com/open-webui/open-webui/archive/refs/tags/v%{version}/%{name}-%{version}.tar.gz
Source1:	%{name}-%{version}-python-sdists.tar.xz
Source2:	%{name}-%{version}-frontend.tar.xz
Source3:	%{name}.service
Source4:	%{name}.sysusers
Source5:	%{name}.sh
Source6:	%{name}-pydeps.py
Patch0:		rank-bm25-0.2.2-setup.patch

BuildRequires:	pkgconfig(python)
BuildRequires:	pkgconfig(pybind11)
BuildRequires:	pkgconfig(re2)
BuildRequires:	pkgconfig(libffi)
BuildRequires:	pkgconfig(systemd)
BuildRequires:	systemd-rpm-macros
BuildRequires:	clang
BuildRequires:	rust
BuildRequires:	cargo
BuildRequires:	python%{pyver}dist(pip)
BuildRequires:	python%{pyver}dist(setuptools)
BuildRequires:	python%{pyver}dist(wheel)
BuildRequires:	python%{pyver}dist(hatchling)
BuildRequires:	python%{pyver}dist(hatch-vcs)
BuildRequires:	python%{pyver}dist(hatch-fancy-pypi-readme)
BuildRequires:	python%{pyver}dist(flit-core)
BuildRequires:	python%{pyver}dist(uv-build)
BuildRequires:	python%{pyver}dist(poetry-core)
BuildRequires:	python%{pyver}dist(cffi)
BuildRequires:	python%{pyver}dist(pybind11)
BuildRequires:	python%{pyver}dist(maturin)
BuildRequires:	python%{pyver}dist(uv-dynamic-versioning)

Requires:	python%{pyver}dist(aiofiles)
Requires:	python%{pyver}dist(aiohappyeyeballs)
Requires:	python%{pyver}dist(aiohttp)
Requires:	python%{pyver}dist(aiosignal)
Requires:	python%{pyver}dist(alembic)
Requires:	python%{pyver}dist(annotated-doc)
Requires:	python%{pyver}dist(annotated-types)
Requires:	python%{pyver}dist(anyio)
Requires:	python%{pyver}dist(argon2-cffi)
Requires:	python%{pyver}dist(argon2-cffi-bindings)
Requires:	python%{pyver}dist(asgiref)
Requires:	python%{pyver}dist(attrs)
Requires:	python%{pyver}dist(azure-core)
Requires:	python%{pyver}dist(bcrypt)
Requires:	python%{pyver}dist(beautifulsoup4)
Requires:	python%{pyver}dist(black)
Requires:	python%{pyver}dist(boto3)
Requires:	python%{pyver}dist(botocore)
Requires:	python%{pyver}dist(brotli)
Requires:	python%{pyver}dist(certifi)
Requires:	python%{pyver}dist(cffi)
Requires:	python%{pyver}dist(chardet)
Requires:	python%{pyver}dist(charset-normalizer)
Requires:	python%{pyver}dist(click)
Requires:	python%{pyver}dist(colorama)
Requires:	python%{pyver}dist(cryptography)
Requires:	python%{pyver}dist(defusedxml)
Requires:	python%{pyver}dist(distro)
Requires:	python%{pyver}dist(fastapi)
Requires:	python%{pyver}dist(frozenlist)
Requires:	python%{pyver}dist(googleapis-common-protos)
Requires:	python%{pyver}dist(greenlet)
Requires:	python%{pyver}dist(grpcio)
Requires:	python%{pyver}dist(h11)
Requires:	python%{pyver}dist(h2)
Requires:	python%{pyver}dist(hiredis)
Requires:	python%{pyver}dist(hpack)
Requires:	python%{pyver}dist(httpcore)
Requires:	python%{pyver}dist(httpcore2)
Requires:	python%{pyver}dist(httptools)
Requires:	python%{pyver}dist(httpx)
Requires:	python%{pyver}dist(httpx2)
Requires:	python%{pyver}dist(hyperframe)
Requires:	python%{pyver}dist(idna)
Requires:	python%{pyver}dist(isodate)
Requires:	python%{pyver}dist(itsdangerous)
Requires:	python%{pyver}dist(jiter)
Requires:	python%{pyver}dist(jmespath)
Requires:	python%{pyver}dist(jsonpatch)
Requires:	python%{pyver}dist(jsonpointer)
Requires:	python%{pyver}dist(jsonschema)
Requires:	python%{pyver}dist(jsonschema-specifications)
Requires:	python%{pyver}dist(ldap3)
Requires:	python%{pyver}dist(loguru)
Requires:	python%{pyver}dist(lxml)
Requires:	python%{pyver}dist(mako)
Requires:	python%{pyver}dist(markdown)
Requires:	python%{pyver}dist(markdown-it-py)
Requires:	python%{pyver}dist(markupsafe)
Requires:	python%{pyver}dist(mdurl)
Requires:	python%{pyver}dist(multidict)
Requires:	python%{pyver}dist(mypy-extensions)
Requires:	python%{pyver}dist(numpy)
Requires:	python%{pyver}dist(openai)
Requires:	python%{pyver}dist(orjson)
Requires:	python%{pyver}dist(packaging)
Requires:	python%{pyver}dist(pathspec)
Requires:	python%{pyver}dist(pillow)
Requires:	python%{pyver}dist(platformdirs)
Requires:	python%{pyver}dist(propcache)
Requires:	python%{pyver}dist(protobuf)
Requires:	python%{pyver}dist(psutil)
Requires:	python%{pyver}dist(pyasn1)
Requires:	python%{pyver}dist(pycparser)
Requires:	python%{pyver}dist(pydantic)
Requires:	python%{pyver}dist(pydantic-core)
Requires:	python%{pyver}dist(pygments)
Requires:	python%{pyver}dist(pyjwt)
Requires:	python%{pyver}dist(pyotp)
Requires:	python%{pyver}dist(python-dateutil)
Requires:	python%{pyver}dist(python-dotenv)
Requires:	python%{pyver}dist(python-mimeparse)
Requires:	python%{pyver}dist(python-multipart)
Requires:	python%{pyver}dist(pytokens)
Requires:	python%{pyver}dist(pytz)
Requires:	python%{pyver}dist(pyyaml)
Requires:	python%{pyver}dist(qrcode)
Requires:	python%{pyver}dist(redis)
Requires:	python%{pyver}dist(referencing)
Requires:	python%{pyver}dist(regex)
Requires:	python%{pyver}dist(requests)
Requires:	python%{pyver}dist(requests-toolbelt)
Requires:	python%{pyver}dist(rich)
Requires:	python%{pyver}dist(rpds-py)
Requires:	python%{pyver}dist(s3transfer)
Requires:	python%{pyver}dist(shellingham)
Requires:	python%{pyver}dist(six)
Requires:	python%{pyver}dist(sniffio)
Requires:	python%{pyver}dist(socksio)
Requires:	python%{pyver}dist(soupsieve)
Requires:	python%{pyver}dist(sqlalchemy)
Requires:	python%{pyver}dist(sse-starlette)
Requires:	python%{pyver}dist(starlette)
Requires:	python%{pyver}dist(tenacity)
Requires:	python%{pyver}dist(tiktoken)
Requires:	python%{pyver}dist(tqdm)
Requires:	python%{pyver}dist(truststore)
Requires:	python%{pyver}dist(typer)
Requires:	python%{pyver}dist(typing-extensions)
Requires:	python%{pyver}dist(typing-inspection)
Requires:	python%{pyver}dist(tzdata)
Requires:	python%{pyver}dist(urllib3)
Requires:	python%{pyver}dist(uvicorn)
Requires:	python%{pyver}dist(uvloop)
Requires:	python%{pyver}dist(watchfiles)
Requires:	python%{pyver}dist(wcwidth)
Requires:	python%{pyver}dist(websockets)
Requires:	python%{pyver}dist(wrapt)
Requires:	python%{pyver}dist(wsproto)
Requires:	python%{pyver}dist(xxhash)
Requires:	python%{pyver}dist(yarl)
Requires:	python%{pyver}dist(youtube-transcript-api)
Requires:	python%{pyver}dist(zstandard)
Requires:	python
Requires:	python(abi) = %{pyver}
# MFA renders SVG. python3.15dist(qrcode) is also provided by
# python-qrcode-core, which does not ship qrcode/image/svg.py.
Requires:	python-qrcode
Recommends:	ollama
# Sync SQLAlchemy postgresql:// URLs load psycopg2. Async uses system psycopg 3, which dlopens libpq.
Requires:	python%{pyver}dist(psycopg2)
Requires:	python%{pyver}dist(psycopg)
Requires:	lib64pq

%description
Open WebUI is a web interface for Ollama and for OpenAI-compatible
APIs. The service listens on 127.0.0.1:8080. Data is stored in
/var/lib/open-webui. ollama is recommended.

This is the upstream slim runtime. There is no bundled torch, chromadb
or local embedding model. Chat works against the system ollama service.
Document retrieval expects PostgreSQL with pgvector (PGVECTOR_DB_URL)
or an external embedding engine.

The license requires the Open WebUI name and logo to stay in place,
except for the small-deployment cases written in LICENSE.

In-browser Pyodide, Kokoro, ONNX, sql.js and the encrypted-channel
WebAssembly module are not included. Programmatic tool calling uses
the Monty worker at %{_libexecdir}/open-webui/monty.

%prep
%setup -q -n %{name}-%{version}
mkdir -p sdists
tar -C sdists -xf %{SOURCE1}
rm -rf sdists/rank_bm25-0.2.2
tar -C sdists -xzf sdists/rank_bm25-0.2.2.tar.gz
rm -f sdists/rank_bm25-0.2.2.tar.gz
pushd sdists/rank_bm25-0.2.2
%patch 0 -p1
popd
# The GitHub archive vendors prebuilt wasm. Nothing under src/ or
# static/ is installed; drop the blobs so they cannot be packaged later.
find . -type f \( -name '*.wasm' -o -name '*.node' \) -print -delete

%build
export TMPDIR="%{_builddir}/tmp"
export CARGO_HOME="%{_builddir}/cargo-home"
mkdir -p "$TMPDIR" "$CARGO_HOME"
export CARGO_NET_OFFLINE=true
export UV_DYNAMIC_VERSIONING_BYPASS=2.3.0
export PIP_DISABLE_PIP_VERSION_CHECK=1
export PIP_NO_INDEX=1
python %{SOURCE6} "%{_builddir}/pydeps" sdists

%install
install -d %{buildroot}%{_prefix}/lib/open-webui/backend
cp -a backend/open_webui %{buildroot}%{_prefix}/lib/open-webui/backend/
cp -a %{_builddir}/pydeps %{buildroot}%{_prefix}/lib/open-webui/pydeps
if [ ! -x %{buildroot}%{_prefix}/lib/open-webui/pydeps/bin/monty ]; then
	echo "pydantic-monty worker was not built" >&2
	exit 1
fi
install -D -m 0755 %{buildroot}%{_prefix}/lib/open-webui/pydeps/bin/monty %{buildroot}%{_libexecdir}/open-webui/monty
rm -rf %{buildroot}%{_prefix}/lib/open-webui/pydeps/bin
install -d %{buildroot}%{_prefix}/lib/open-webui/build
tar -C %{buildroot}%{_prefix}/lib/open-webui/build -xf %{SOURCE2}
cp -a CHANGELOG.md %{buildroot}%{_prefix}/lib/open-webui/CHANGELOG.md
python -c 'import json,pathlib; pathlib.Path("%{buildroot}%{_prefix}/lib/open-webui/package.json").write_text(json.dumps({"name":"open-webui","version":"%{version}"})+"\n")'
sed -i '1{/^#!/d}' %{buildroot}%{_prefix}/lib/open-webui/pydeps/rank_bm25.py
python -m compileall -q -f %{buildroot}%{_prefix}/lib/open-webui/backend %{buildroot}%{_prefix}/lib/open-webui/pydeps
install -D -m 0755 %{SOURCE5} %{buildroot}%{_bindir}/open-webui
install -D -m 0644 %{SOURCE3} %{buildroot}%{_unitdir}/open-webui.service
install -D -m 0644 %{SOURCE4} %{buildroot}%{_sysusersdir}/open-webui.conf
install -d %{buildroot}%{_localstatedir}/lib/open-webui
install -d %{buildroot}%{python3_sitelib}
cat > %{buildroot}%{python3_sitelib}/open-webui.pth <<'EOF'
%{_prefix}/lib/open-webui/backend
%{_prefix}/lib/open-webui/pydeps
EOF
# Upstream trees mark Python modules and SVG assets executable.
find %{buildroot}%{_prefix}/lib/open-webui -type f -exec chmod a-x,go-w {} +
if find %{buildroot}%{_prefix}/lib/open-webui -type f \( -name '*.wasm' -o -name '*.node' \) | grep -q .; then
	echo "prebuilt wasm or node binary in the payload" >&2
	exit 1
fi

%files
%license LICENSE LICENSE_HISTORY LICENSE_NOTICE
%{_bindir}/open-webui
%{_libexecdir}/open-webui/monty
%{_unitdir}/open-webui.service
%{_sysusersdir}/open-webui.conf
%{python3_sitelib}/open-webui.pth
%{_prefix}/lib/open-webui
%attr(0700, open-webui, open-webui) %{_localstatedir}/lib/open-webui
