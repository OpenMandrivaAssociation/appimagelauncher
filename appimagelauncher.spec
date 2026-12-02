%define oname AppImageLauncher
Name:		appimagelauncher
Version:	3.0.0
Release:	0.beta.3
License:	MIT
Group:		Graphical desktop/Other
Summary:	AppImage system integration
URL:		https://github.com/TheAssassin/AppImageLauncher
Source0:	https://github.com/TheAssassin/AppImageLauncher/archive/refs/tags/v%{version}-beta-3/%{oname}-%{version}-beta-3.tar.gz
Source1:	https://github.com/AppImageCommunity/AppImageUpdate/archive/refs/tags/2.0.0-alpha-1-20251018/AppImageUpdate-2.0.0-alpha-1-20251018.tar.gz
Source2:	https://github.com/AppImageCommunity/zsync2/archive/refs/tags/2.0.0-alpha-1-20250926/zsync2-2.0.0-alpha-1-20250926.tar.gz
Source3:	https://github.com/AppImageCommunity/libappimage/archive/d326d15c8a9299d3f135be8282f6545b32805996/libappimage-d326d15c8a9299d3f135be8282f6545b32805996.tar.gz
Source4:	https://github.com/libcpr/cpr/archive/refs/tags/1.15.1/cpr-1.15.1.tar.gz
Source5:	https://github.com/Taywee/args/archive/refs/tags/6.4.7/args-6.4.7.tar.gz
Source6:	https://github.com/AppImageCommunity/xdg-utils-cxx/archive/d7da7ed523fafa5ddd8ec6e2208714de99c7c233/xdg-utils-cxx-d7da7ed523fafa5ddd8ec6e2208714de99c7c233.tar.gz
Patch0:		appimagelauncher-3.0.0-beta-3.patch
Patch1:		libappimage-offline-xdg.patch
Patch2:		zsync2-outoffset.patch
BuildRequires:	cmake
BuildRequires:	ninja
BuildRequires:	make
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool-base
BuildRequires:	qmake5
BuildRequires:	xxd
BuildRequires:	qt5-linguist-tools
BuildRequires:	argagg
BuildRequires:	glibc-static-devel
BuildRequires:	stdc++-static-devel
# cmake(Boost) is also provided by cmake's FindBoost module, which does not
# ship the headers. Boost.Algorithm includes headers from many other
# header-only components, and those split devel packages do not require
# each other.
BuildRequires:	lib64boost-devel
BuildRequires:	cmake(nlohmann_json)
BuildRequires:	pkgconfig(glib-2.0)
BuildRequires:	pkgconfig(cairo)
BuildRequires:	pkgconfig(librsvg-2.0)
BuildRequires:	pkgconfig(libarchive)
BuildRequires:	pkgconfig(liblzma)
BuildRequires:	pkgconfig(libzstd)
BuildRequires:	pkgconfig(zlib)
BuildRequires:	pkgconfig(squashfuse)
BuildRequires:	pkgconfig(squashfuse_ll)
BuildRequires:	pkgconfig(x11)
BuildRequires:	pkgconfig(xpm)
BuildRequires:	pkgconfig(libcurl)
BuildRequires:	pkgconfig(openssl)
BuildRequires:	pkgconfig(libgcrypt)
BuildRequires:	pkgconfig(gpgme) >= 1.10.0
BuildRequires:	pkgconfig(Qt5Core)
BuildRequires:	pkgconfig(Qt5Widgets)
BuildRequires:	pkgconfig(Qt5DBus)
BuildRequires:	pkgconfig(Qt5Quick)
BuildRequires:	pkgconfig(Qt5QuickWidgets)
BuildRequires:	pkgconfig(Qt5Qml)

%description
Integrate AppImages into the application launcher, and manage, update and
remove them from there. Double-click an AppImage to open it, without having
to make it executable first.

%prep
%setup -q -n %{oname}-%{version}-beta-3
%patch 0 -p1

# versioning.cmake refuses to configure unless this file exists and git
# rev-parse fails. The unpacked tree is not a git checkout.
printf '96cb937\n' > cmake/GIT_COMMIT

# The upstream script rejects glibc symbol versions newer than 2.17.
# That check cannot pass on a current glibc.
printf '#!/bin/bash\nexit 0\n' > src/binfmt-bypass/fix-preload-library.sh
chmod 0755 src/binfmt-bypass/fix-preload-library.sh

sed -i '1s|python3|python|' i18n/auto-translate.py
rm -f resources/fallback-icons/.gitignore

mkdir -p %{_builddir}/AppImageUpdate
tar -C %{_builddir}/AppImageUpdate --strip-components=1 -xf %{SOURCE1}
mkdir -p %{_builddir}/zsync2
tar -C %{_builddir}/zsync2 --strip-components=1 -xf %{SOURCE2}
patch -p1 --fuzz=0 -d %{_builddir}/zsync2 -i %{PATCH2}
mkdir -p %{_builddir}/libappimage
tar -C %{_builddir}/libappimage --strip-components=1 -xf %{SOURCE3}
mkdir -p %{_builddir}/cpr
tar -C %{_builddir}/cpr --strip-components=1 -xf %{SOURCE4}
mkdir -p %{_builddir}/args
tar -C %{_builddir}/args --strip-components=1 -xf %{SOURCE5}
mkdir -p %{_builddir}/xdg-utils-cxx
tar -C %{_builddir}/xdg-utils-cxx --strip-components=1 -xf %{SOURCE6}

patch -p1 --fuzz=0 -d %{_builddir}/libappimage -i %{PATCH1}

%build
# The cmake macro forces BUILD_SHARED_LIBS and CMAKE_SKIP_RPATH. The
# private libraries need an install rpath, and cpr must be static so it
# is not installed into the system libdir.
# qt5-linguist-tools ships lupdate in %{_libdir}/qt5/bin, not /usr/bin.
export PATH="%{_libdir}/qt5/bin:${PATH}"
%cmake \
	-G Ninja \
	-DCMAKE_SKIP_RPATH:BOOL=OFF \
	-DBUILD_SHARED_LIBS:BOOL=OFF \
	-DFETCHCONTENT_FULLY_DISCONNECTED:BOOL=ON \
	-DFETCHCONTENT_SOURCE_DIR_APPIMAGEUPDATE:PATH=%{_builddir}/AppImageUpdate \
	-DFETCHCONTENT_SOURCE_DIR_ZSYNC2:PATH=%{_builddir}/zsync2 \
	-DFETCHCONTENT_SOURCE_DIR_LIBAPPIMAGE:PATH=%{_builddir}/libappimage \
	-DFETCHCONTENT_SOURCE_DIR_CPR:PATH=%{_builddir}/cpr \
	-DFETCHCONTENT_SOURCE_DIR_ARGS:PATH=%{_builddir}/args \
	-DXDGUTILS_SOURCE_DIR:PATH=%{_builddir}/xdg-utils-cxx \
	-DUSE_SYSTEM_SQUASHFUSE:BOOL=ON \
	-DBUILD_TESTING:BOOL=OFF \
	-DCPR_USE_SYSTEM_CURL:BOOL=ON \
	-DCPR_FORCE_USE_SYSTEM_CURL:BOOL=ON \
	-DCPR_BUILD_TESTS:BOOL=OFF \
	-DCPR_ENABLE_INSTALL:BOOL=OFF \
	-DARGS_BUILD_EXAMPLE:BOOL=OFF \
	-DARGS_BUILD_UNITTESTS:BOOL=OFF \
	-DARGS_MAIN_PROJECT:BOOL=OFF \
	-Dbuild_32bit_preload_library:BOOL=OFF \
	-DENABLE_UPDATE_HELPER:BOOL=ON \
	-DBUILD_QT_UI:BOOL=ON

%ninja_build

%install
DESTDIR=%{buildroot} cmake --install build --component APPIMAGELAUNCHER
DESTDIR=%{buildroot} cmake --install build --component APPIMAGELAUNCHER_CLI

%files
%license LICENSE.txt
%{_bindir}/AppImageLauncher
%{_bindir}/AppImageLauncherSettings
%{_bindir}/ail-cli
%{_bindir}/appimagelauncherd
%{_prefix}/lib/binfmt.d/appimagelauncher.conf
%{_userunitdir}/appimagelauncherd.service
%{_libdir}/appimagelauncher
%{_datadir}/appimagelauncher
%{_datadir}/applications/appimagelauncher.desktop
%{_datadir}/applications/appimagelaunchersettings.desktop
%{_datadir}/applications/appimagelauncherd.desktop
%{_datadir}/applications/ail-cli.desktop
%{_datadir}/icons/hicolor/*/apps/AppImageLauncher.*
%{_mandir}/man1/AppImageLauncher.1*
%{_datadir}/mime/packages/appimage.xml
