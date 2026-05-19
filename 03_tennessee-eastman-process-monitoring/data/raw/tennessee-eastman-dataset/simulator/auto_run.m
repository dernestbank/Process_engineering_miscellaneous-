% Configuration
mode = 'mode1';
modelName = ['MultiLoop_' mode];

% Load the model once before loop
load_system(modelName);

for faultNum = 1:21
    dist = zeros(1,28);
    dist(faultNum) = 1;
    for batchNum = 1:10
        fault = num2str(faultNum);
        batch = num2str(batchNum);

        % Run the simulation
        simOut = sim(modelName);

        % variables are saved at the end of a run:
        % tout    -  the elapsed time (hrs), length N.
        % simout  -  the TE plant outputs, N by 41 matrix
        % OpCost  -  the instantaneous operating cost, $/hr, length N
        % xmv     -  the TE plant manipulated variables, N by 12 matrix

        % Close all figures (e.g., from scopes)
        close all;

        % Extract outputs
        % tout = simOut.tout;
        % simout = simOut.get('simout');  % Adjust if output is named differently

        % Combine data
        dataToSave = [tout, simout, xmv, OpCost];

        % Create headers
        [~, measNumCols] = size(simout);
        [~, xmvNumCols] = size(xmv);
        headers = ['Time (h)', arrayfun(@(i) sprintf('XMEAS-%d', i), 1:measNumCols, 'UniformOutput', false), arrayfun(@(i) sprintf('XMV-%d', i), 1:xmvNumCols, 'UniformOutput', false), 'operational_cost'];
        headersCell = headers(:)';

        % Write to Excel
        filename = [mode, '_', fault, '_', batch, '.xlsx'];
        xlswrite(filename, headersCell, 'Sheet1', 'A1');
        xlswrite(filename, dataToSave, 'Sheet1', 'A2');

        disp(['Saved: ', filename]);
    end
end

% Optionally close the model afterward
close_system(modelName, 0);  % 0 = do not save changes
