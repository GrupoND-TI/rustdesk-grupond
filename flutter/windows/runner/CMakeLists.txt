cmake_minimum_required(VERSION 3.14)
project(runner LANGUAGES CXX)

# Define the application target. To change its name, change BINARY_NAME in the
# top-level CMakeLists.txt, not the value here, or `flutter run` will no longer
# work.
#
# Any new source files that you add to the application should be added here.
add_executable(${BINARY_NAME} WIN32
  "flutter_window.cpp"
  "main.cpp"
  "utils.cpp"
  "win32_desktop.cpp"
  "win32_window.cpp"
  "${FLUTTER_MANAGED_DIR}/generated_plugin_registrant.cc"
  "Runner.rc"
  "runner.exe.manifest"
)

# Apply the standard set of build settings. This can be removed for applications
# that need different build settings.
apply_standard_settings(${BINARY_NAME})

# Add preprocessor definitions for the build version.
target_compile_definitions(${BINARY_NAME} PRIVATE "FLUTTER_VERSION=\"${FLUTTER_VERSION}\"")
target_compile_definitions(${BINARY_NAME} PRIVATE "FLUTTER_VERSION_MAJOR=${FLUTTER_VERSION_MAJOR}")
target_compile_definitions(${BINARY_NAME} PRIVATE "FLUTTER_VERSION_MINOR=${FLUTTER_VERSION_MINOR}")
target_compile_definitions(${BINARY_NAME} PRIVATE "FLUTTER_VERSION_PATCH=${FLUTTER_VERSION_PATCH}")
target_compile_definitions(${BINARY_NAME} PRIVATE "FLUTTER_VERSION_BUILD=${FLUTTER_VERSION_BUILD}")

# Disable Windows macros that collide with C++ standard library functions.
target_compile_definitions(${BINARY_NAME} PRIVATE "NOMINMAX")

# Add dependency libraries and include directories. Add any application-specific
# dependencies here.
target_link_libraries(${BINARY_NAME} PRIVATE flutter flutter_wrapper_app)
target_include_directories(${BINARY_NAME} PRIVATE "${CMAKE_SOURCE_DIR}")

# GrupoND: eleva o nivel de execucao para highestAvailable pelo linker (evita o
# conflito de manifesto do mt.exe / LNK1327 que da ao editar runner.exe.manifest).
# Faz a instancia elevada por credenciais (Request Elevation -> transmitir usuario/
# senha de admin) rodar em alta integridade, que entao escala para SYSTEM e alcanca
# o UAC/secure desktop. Usuario padrao abre sem prompt; admin local recebe UAC ao abrir.
if(MSVC)
  target_link_options(${BINARY_NAME} PRIVATE "/MANIFESTUAC:\"level='highestAvailable' uiAccess='false'\"")
endif()

# GrupoND: embute o runtime do Visual C++ (msvcp140/vcruntime140/vcruntime140_1/...)
# ao lado do rustdesk.exe, para rodar em maquina limpa SEM o VC++ Redistributable
# instalado. Sem isso, plugins C++ do Flutter (ex.: desktop_drop_plugin.dll) dao
# "Imagem Incorreta" / Bad Image 0xc0e90002 ao carregar. O empacotador portatil
# empacota toda a pasta Release, entao as DLLs copiadas aqui viajam no Setup.exe.
if(MSVC)
  set(CMAKE_INSTALL_SYSTEM_RUNTIME_LIBS_SKIP ON)
  include(InstallRequiredSystemLibraries)
  foreach(runtime_lib ${CMAKE_INSTALL_SYSTEM_RUNTIME_LIBS})
    add_custom_command(TARGET ${BINARY_NAME} POST_BUILD
      COMMAND ${CMAKE_COMMAND} -E copy_if_different
        "${runtime_lib}" "$<TARGET_FILE_DIR:${BINARY_NAME}>"
      VERBATIM)
  endforeach()
endif()

# Run the Flutter tool portions of the build. This must not be removed.
add_dependencies(${BINARY_NAME} flutter_assemble)
