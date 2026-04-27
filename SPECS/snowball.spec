# RU: TODO: Алгоритмы доступны, но ещё не упакованы:
# EN: TODO: Algorithms are available but not packaged yet:
# RU: - Ada
# EN: - Ada
# RU: - C#
# EN: - C#
# RU: - Go
# EN: - Go
# RU: - JavaScript
# EN: - JavaScript
# RU: - Pascal
# EN: - Pascal
# RU: - Rust
# EN: - Rust

%global giturl  https://github.com/snowballstem/snowball

Name:           snowball
Version:        3.0.1
Release:        1%{?dist}
Summary:        Snowball compiler and stemming algorithms
Summary(ru):    Компилятор Snowball и алгоритмы стемминга
License:        BSD-3-Clause
URL:            https://snowballstem.org/
Source0:        %{giturl}/archive/v%{version}/%{name}-%{version}.tar.gz
# RU: Тестовые данные для компилятора
# EN: Test data for the compiler
Source1:        https://github.com/snowballstem/snowball-data/archive/refs/heads/master.tar.gz
# RU: Сборка shared-библиотеки вместо static
# EN: Build shared library instead of static
Patch0:         %{name}-sharedlib.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  perl
BuildRequires:  python3-devel
BuildRequires:  python3-docutils
BuildRequires:  python3-Pygments

%ifarch %{java_arches}
# RU: Java зависимости
# EN: Java dependencies
BuildRequires:  java-devel
BuildRequires:  javapackages-tools
%endif

%global desc %{expand:Snowball is a small string processing language for creating stemming
algorithms for use in Information Retrieval, plus a collection of stemming
algorithms implemented using it.

Snowball was originally designed and built by Martin Porter. Martin retired
from development in 2014 and Snowball is now maintained as a community
project. The name Snowball is a tribute to SNOBOL and also a metaphor for how
the project grows by gathering contributions over time.}

%global langlist %{expand:Algorithms are available for the following languages:
- Arabic
- Armenian
- Basque
- Catalan
- Danish
- Dutch
- English (Standard, Porter)
- Esperanto
- Estonian
- Finnish
- French
- German
- Greek
- Hindi
- Hungarian
- Indonesian
- Irish
- Italian
- Lithuanian
- Nepali
- Norwegian
- Portuguese
- Romanian
- Russian
- Serbian
- Spanish
- Swedish
- Tamil
- Turkish
- Yiddish}

%description
%desc
The Snowball compiler translates a Snowball program into source code in other
languages.

%description -l ru
%desc
Компилятор Snowball переводит программы Snowball в исходный код для других
языков.

%package -n libstemmer
Summary:        Stemming algorithms in C
Summary(ru):    Алгоритмы стемминга на C

%description -n libstemmer
Stemming algorithms implemented in C.

%description -l ru -n libstemmer
Алгоритмы стемминга, реализованные на C.

%package -n libstemmer-devel
Summary:        Development files for libstemmer
Summary(ru):    Файлы для разработки libstemmer
Requires:       libstemmer%{?_isa} = %{version}-%{release}

%description -n libstemmer-devel
Header files and shared library symlink for libstemmer.

%description -l ru -n libstemmer-devel
Заголовочные файлы и ссылки на shared-библиотеку libstemmer.

%ifarch %{java_arches}
%package -n snowball-java
Summary:        Stemming algorithms in Java
Summary(ru):    Алгоритмы стемминга на Java
BuildArch:      noarch

%description -n snowball-java
Stemming algorithms implemented in Java.

%description -l ru -n snowball-java
Алгоритмы стемминга, реализованные на Java.
%endif

%package -n python3-snowballstemmer
Summary:        Stemming algorithms in Python 3
Summary(ru):    Алгоритмы стемминга на Python 3
BuildArch:      noarch

%description -n python3-snowballstemmer
Stemming algorithms implemented in Python 3.

%description -l ru -n python3-snowballstemmer
Алгоритмы стемминга, реализованные на Python 3.

%prep
%autosetup -p1 -b 1

# RU: Исправляем ошибку RST
# EN: Fix RST escaping issue
sed -i 's/\(libstemmer_c-\)\*/\1\\*/' doc/libstemmer_c_README

# RU: Не собираем Python пакет через make — используем pyproject
# EN: Do not build Python package via make — use pyproject
sed -Ei 's@\$\(python\) -m build [^\)]*@cp -a * ../../python@' GNUmakefile
ln -s ../libstemmer/modules.txt python
ln -s . python/src

cd python

%build
# RU: Сборка компилятора и C-библиотеки
# EN: Build compiler and C library
sed -i 's|^\(EXECFLAGS=\).*|\1%{build_cflags}|' GNUmakefile
%make_build

%ifarch %{java_arches}
# RU: Сборка Java-алгоритмов
# EN: Build Java algorithms
%make_build dist_libstemmer_java
cd dist
tar xf libstemmer_java-%{version}.tar.*
cd -
cd dist/libstemmer_java-%{version}
mkdir -p classes
javac -d classes java/org/tartarus/snowball/{,ext/}*.java
jar -c -f snowball.jar -C classes org/
cd -
%endif

# RU: Сборка Python-алгоритмов
# EN: Build Python algorithms
unlink python/modules.txt
unlink python/src
%make_build dist_libstemmer_python
cd python
%pyproject_wheel
cd -

# RU: Конвертируем документацию RST -> HTML
# EN: Convert documentation RST -> HTML
rst2html --no-datestamp README.rst README.html
rst2html --no-datestamp doc/libstemmer_c_README libstemmer/README.html
rst2html --no-datestamp doc/libstemmer_java_README java/README.html
rst2html --no-datestamp doc/libstemmer_python_README python/README.html

%install
# RU: Установка компилятора
# EN: Install compiler
install -d %{buildroot}%{_bindir}
install -p -m 0755 snowball stemwords %{buildroot}%{_bindir}/

# RU: Установка C-библиотеки
# EN: Install C library
install -d %{buildroot}%{_libdir}
install -p -m 0644 libstemmer.so.0.0.0 %{buildroot}%{_libdir}/
ln -s libstemmer.so.0.0.0 %{buildroot}%{_libdir}/libstemmer.so.0
ln -s libstemmer.so.0 %{buildroot}%{_libdir}/libstemmer.so

# RU: Установка заголовков
# EN: Install headers
install -d %{buildroot}%{_includedir}
install -p -m 0644 include/*.h %{buildroot}%{_includedir}/

%ifarch %{java_arches}
# RU: Установка Java-алгоритмов
# EN: Install Java algorithms
cd dist/libstemmer_java-%{version}
install -d %{buildroot}%{_javadir}
install -p -m 0644 snowball.jar %{buildroot}%{_javadir}/
cd -
%endif

# RU: Установка Python-алгоритмов
# EN: Install Python algorithms
cd python
%pyproject_install
cd -

%check
# RU: Проверка компилятора
# EN: Compiler tests
export LD_LIBRARY_PATH=%{buildroot}%{_libdir}
mv ../snowball-data-master ../snowball-data
%make_build check
%ifarch %{java_arches}
%make_build check_java
%endif
export %{py3_test_envvars} PYTHONSAFEPATH=1
%make_build check_python

%post -n libstemmer -p /sbin/ldconfig
%postun -n libstemmer -p /sbin/ldconfig

%files
%license COPYING
%doc NEWS README.html
%{_bindir}/snowball
%{_bindir}/stemwords

%files -n libstemmer
%license COPYING
%doc libstemmer/README.html
%attr(0755,root,root) %{_libdir}/libstemmer.so.0{,.*}

%files -n libstemmer-devel
%doc examples/stemwords.c
%{_includedir}/libstemmer.h
%{_libdir}/libstemmer.so

%ifarch %{java_arches}
%files -n snowball-java
%license COPYING
%doc java/README.html
%{_javadir}/snowball.jar
%endif

%files -n python3-snowballstemmer
%doc python/README.html
/usr/lib/python3.12/site-packages/snowballstemmer/*
/usr/lib/python3.12/site-packages/snowballstemmer-3.0.1.dist-info/*

%changelog
* Wed Jan 28 2026 NiceOS Team <niceos@ncsgp.ru> - 3.0.1-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
