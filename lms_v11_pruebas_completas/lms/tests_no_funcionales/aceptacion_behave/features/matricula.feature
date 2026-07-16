Feature: Matrícula de estudiantes en cursos
  Como estudiante
  Quiero matricularme en cursos disponibles
  Para poder cursarlos durante el período académico

  Scenario: Un estudiante se matricula en un curso con cupos disponibles
    Given un curso "Bases de Datos I" con 1 cupos disponibles
    And un estudiante registrado con usuario "bdd_matricula1" y contraseña "ClaveSegura123"
    And el usuario "bdd_matricula1" inicia sesión con contraseña "ClaveSegura123"
    When el estudiante se matricula en el curso "Bases de Datos I"
    Then la matrícula queda registrada correctamente
    And el estudiante recibe una notificación de matrícula exitosa

  Scenario: Un estudiante no puede matricularse si no hay cupos
    Given un curso "Redes I" con 0 cupos disponibles
    And un estudiante registrado con usuario "bdd_matricula2" y contraseña "ClaveSegura123"
    And el usuario "bdd_matricula2" inicia sesión con contraseña "ClaveSegura123"
    When el estudiante se matricula en el curso "Redes I"
    Then la matrícula no se registra

  Scenario: Un estudiante cancela una matrícula existente
    Given un curso "Programación I" con 5 cupos disponibles
    And un estudiante registrado con usuario "bdd_matricula3" y contraseña "ClaveSegura123"
    And el usuario "bdd_matricula3" inicia sesión con contraseña "ClaveSegura123"
    And el estudiante ya está matriculado en el curso "Programación I"
    When el estudiante cancela su matrícula en el curso "Programación I"
    Then la matrícula queda inactiva
