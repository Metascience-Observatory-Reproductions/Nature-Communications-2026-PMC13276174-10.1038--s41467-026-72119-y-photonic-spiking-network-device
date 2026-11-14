% Regenerate values of sheet "Fig. S9" (Source Data, Lu et al., Nature Communications 17: 5367, 2026)
% from MATLAB's seeded Mersenne Twister stream. Runs in MATLAB and in GNU Octave.
%   K1:K93 = 3.605 + 2*rand      (rows 1-93 of column K)
%   E2:E93 = 1.836 + 1*rand      (rows 2-93 of column E; the same draws 1-92, re-seeded)
% The sheet stores three decimals, so published and generated must agree to within 0.0005.
% Octave: run from this folder (mt19937_seed42_state.txt holds RandomState(42)'s state).

rows = csvread('fig_s9.csv', 1, 0);        % header row skipped; column 1 is sheet_row, then A..AB
colE = rows(:, 1 + 5);                      % column E
colK = rows(:, 1 + 11);                     % column K
tol = 0.0005 + 1e-12;

if exist('OCTAVE_VERSION', 'builtin')
  rand('state', load('mt19937_seed42_state.txt'));
else
  rng(42);
end
u = rand(93, 1);

gK = 3.605 + 2 * u;                         % K1:K93
gE = 1.836 + 1 * u(1:92);                   % E2:E93
okK = abs(colK(1:93) - gK) <= tol;
okE = abs(colE(2:93) - gE) <= tol;
fprintf('K1:K93: %d of %d reproduced\n', nnz(okK), numel(okK));
fprintf('E2:E93: %d of %d reproduced\n', nnz(okE), numel(okE));
fprintf('\n%d of %d claimed cells reproduced in MATLAB/Octave.\n', nnz(okK) + nnz(okE), numel(okK) + numel(okE));
