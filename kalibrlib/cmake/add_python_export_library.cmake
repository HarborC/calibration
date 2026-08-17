function(add_python_export_library TARGET_NAME)
  # 查找 Python 和 Boost
  find_package(PythonLibs REQUIRED)
  include_directories(${PYTHON_INCLUDE_DIRS})
  execute_process(
    COMMAND ${PYTHON_EXECUTABLE} -c "import numpy; print(numpy.get_include())"
    RESULT_VARIABLE NUMPY_INCLUDE_RESULT
    OUTPUT_VARIABLE NUMPY_INCLUDE_DIR
    OUTPUT_STRIP_TRAILING_WHITESPACE
  )
  if(NUMPY_INCLUDE_RESULT EQUAL 0)
    include_directories(${NUMPY_INCLUDE_DIR})
  else()
    message(FATAL_ERROR "NumPy headers are required to build Python extensions")
  endif()

  if(APPLE)
    set(BOOST_COMPONENTS system)
  else()
    set(BOOST_COMPONENTS)
  endif()

  string(REGEX MATCH "^[0-9]+\\.[0-9]+" PYTHON_VERSION_SHORT "${PYTHONLIBS_VERSION_STRING}")
  string(REPLACE "." "" PYTHON_VERSION_NUM ${PYTHON_VERSION_SHORT})

  if(PYTHONLIBS_VERSION_STRING VERSION_LESS 3)
    find_package(Boost QUIET)
    if(Boost_VERSION LESS 106700)
      list(APPEND BOOST_COMPONENTS python)
    else()
      list(APPEND BOOST_COMPONENTS python27)
    endif()
  else()
    list(APPEND BOOST_COMPONENTS python${PYTHON_VERSION_NUM})
  endif()

  find_package(Boost REQUIRED COMPONENTS ${BOOST_COMPONENTS})

  # 创建库目标
  add_library(${TARGET_NAME} SHARED ${ARGN})
  target_link_libraries(${TARGET_NAME}
    ${PYTHON_LIBRARY}
    ${Boost_LIBRARIES}
  )

  # 安装路径设定（根据常规路径）
  install(TARGETS ${TARGET_NAME}
    ARCHIVE DESTINATION lib
    LIBRARY DESTINATION lib
  )

  get_directory_property(AMCF ADDITIONAL_MAKE_CLEAN_FILES)
  list(APPEND AMCF ${PYTHON_LIB_DIR}/${PYLIB_OUTPUT_NAME})
  set_directory_properties(PROPERTIES ADDITIONAL_MAKE_CLEAN_FILES "${AMCF}")
endfunction()
