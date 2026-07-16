Feature: Autenticación de usuarios
  Como usuario del sistema LMS
  Quiero poder iniciar y cerrar sesión
  Para acceder a las funciones que corresponden a mi rol

  Scenario: Inicio de sesión exitoso de un estudiante
    Given un estudiante registrado con usuario "bdd_estudiante" y contraseña "ClaveSegura123"
    When el usuario "bdd_estudiante" inicia sesión con contraseña "ClaveSegura123"
    Then el inicio de sesión es exitoso
    And puede acceder al panel principal

  Scenario: Inicio de sesión con contraseña incorrecta
    Given un estudiante registrado con usuario "bdd_estudiante2" y contraseña "ClaveSegura123"
    When el usuario "bdd_estudiante2" inicia sesión con contraseña "clave-equivocada"
    Then el inicio de sesión falla

  Scenario: Un usuario no autenticado no puede ver el panel principal
    When un visitante intenta acceder al panel principal sin iniciar sesión
    Then el sistema lo redirige a la página de inicio de sesión
