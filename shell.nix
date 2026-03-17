{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  name = "oak-client-dev";

  buildInputs = with pkgs; [
    nodejs_20
    nodePackages.npm
  ];

  shellHook = ''
    echo "🩸 ОАК Интерпретатор — dev shell"
    echo "Node: $(node --version)"
    echo "npm:  $(npm --version)"
    echo ""
    echo "Команды:"
    echo "  npm install   — установить зависимости"
    echo "  npm run dev   — запустить Vite dev server"
  '';
}
