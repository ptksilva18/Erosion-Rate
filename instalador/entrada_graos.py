"""O começo de cada processo que leva os grãos no programa empacotado (execucao/levar_graos.GRAOS_EMPACOTADO): o mesmo de
`python -m execucao.levar_graos`. É um executável à parte porque o do programa não tem saída de texto, e é por ela que o andamento se sabe."""
from execucao.levar_graos import main

if __name__ == "__main__":
    main()
