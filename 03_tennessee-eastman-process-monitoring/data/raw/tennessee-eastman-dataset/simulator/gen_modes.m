% --- Configuration ---
mode = 'mode1';
modelName = ['MultiLoop_' mode];
stopTimeHours = 5;  % simulation horizon in hours
numBatches = 500;    % total runs desired

% Load TE model
load('Mode1xInitial.mat')
load_system(modelName);

u0=[63.053, 53.98, 24.644, 61.302, 22.21, 40.064, 38.10, 46.534, 47.446, 41.106, 18.114, 50]; % Based on table 3 in the original paper
% D feed flow, E feed flow, A feed flow, A and C feed flow, compressor
% recycle valve, purge valve, separator pot liquid flow, stripper liquid
% product flow, stripper steam valve, reactor cooling water flow, condenser
% cooling water flow, agitator speed

% Each of the manipulated variables is speoifibdby setting the corresponding 
% XMV variable to a value between 0 and 100.  The base case values are the
% initial values of the XMV variables. The ranges of all the XMV variables are O-100.
% The low limits shown here are the actual or-s variable values which 
% correspond to XMV ci>= 0.0. Likewise_ the  high limits shown here are 
% the actual p&s variable values which correspond to XMV (i)‘= 100.0.

u0_sets = u0 .* (0.9 + 0.2*rand(numBatches,12));
totalIterations = numBatches;
fprintf('Starting %d simulations...\n', totalIterations);
for batchNum = 1:numBatches
    % --- Generate a new u0 automatically (randomized example) ---
    perturbationFactor = rand(1, numel(u0));    % scaling between 0.9–1.1
    this_u0 = u0 .* perturbationFactor;
    
    % Optionally ensure bounds [0, 1    00]
    this_u0 = max(0, min(100, this_u0));

    % Push u0 values into workspace variables expected by model
    for i = 1:12
        assignin('base', sprintf('xmv%d_0', i), this_u0(i));
    end
    
    % Reset disturbances
    dist = zeros(1,28);
    assignin('base','dist',dist);
    
    % Ensure Ts_save and other required workspace variables are present
    assignin('base','Ts_base',0.0005);
    assignin('base','Ts_save',1/60);
    
    set_param(modelName, 'StopFcn', '');
    % Run simulation
    simOut = sim(modelName, ...
        'StopTime', num2str(stopTimeHours), ...
        'SaveOutput', 'on', ...
        'SaveFormat', 'StructureWithTime');
    
    
    % Extract outputs
    tout = simOut.tout;
    simout = simOut.get('simout'); 
    xmv = simOut.get('xmv'); 
    OpCost = simOut.get('OpCost'); % check the model for correct logged signal name
    
    % Save results
    dataToSave = [tout, simout, xmv, OpCost];

    % Create headers
    [~, measNumCols] = size(simout);
    [~, xmvNumCols] = size(xmv);
    headers = ['Time (h)', arrayfun(@(i) sprintf('XMEAS-%d', i), 1:measNumCols, 'UniformOutput', false), arrayfun(@(i) sprintf('XMV-%d', i), 1:xmvNumCols, 'UniformOutput', false), 'operational_cost'];
    headersCell = headers(:)';
    
    % Define output folder
    outDir = fullfile(pwd, 'results');  % creates "results" under current folder
    if ~exist(outDir, 'dir')
        mkdir(outDir);
    end
    
    % Compose filename with path
    filename = fullfile(outDir, [mode, '_Batch_', num2str(batchNum), '.xlsx']);
    
    % Write
    xlswrite(filename, headersCell, 'Sheet1', 'A1');
    xlswrite(filename, dataToSave, 'Sheet1', 'A2');

    if mod(batchNum, 10) == 0 || batchNum == totalIterations
        percent = batchNum / totalIterations * 100;
        
        % This line prints, uses \b to move the cursor back, and overwrites the previous line.
        fprintf('Progress: %d/%d (%.1f%%) complete\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b\b', batchNum, totalIterations, percent);
    end
    end
fprintf('\nSimulation finished.\n');
close_system(modelName,0);