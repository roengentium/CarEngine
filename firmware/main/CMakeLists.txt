idf_component_register(SRCS "main.c" "../supervisor.c" INCLUDE_DIRS ".." REQUIRES driver esp_adc esp_timer esp_system)
target_compile_options(${COMPONENT_LIB} PRIVATE -Wall -Wextra -Werror -Wno-unused-parameter -Wno-missing-field-initializers)
