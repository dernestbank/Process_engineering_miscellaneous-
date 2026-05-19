%% Sequential perturbation test (robust save + setpoints) – TE units = hours
clear; clc;

% -------------------------------------------------------------------------
% Initialization
% -------------------------------------------------------------------------
load('Mode1xInitial.mat');
run('Mode_1_Init.m');

mode      = 'mode1';
modelName = ['MultiLoop_' mode];
load_system(modelName);
set_param(modelName,'StopFcn','');
assignin('base','ignoreTrips',true);

u0 = [63.053 53.98 24.644 61.302 22.21 40.064 38.10 ...
       46.534 47.446 41.106 18.114 50];
nU = numel(u0);

% -------------------------------------------------------------------------
% Timing  (hours)
% -------------------------------------------------------------------------
startupHrs = 0.5;                      % 30 min startup hold
segStepHrs = 1;                        % each condition = 1 h
mult = [1 1.03 1 1 1 0.97 1 1 1 0.97 1 1 1 1.03 1];  % custom pattern
tLocal = (0:numel(mult)-1)*segStepHrs; % 0–14 h
segHrs  = (numel(mult)-1)*segStepHrs;  % 14 h per variable
totalH  = startupHrs + segHrs*nU;

% -------------------------------------------------------------------------
% Build schedule
% -------------------------------------------------------------------------
tAll = [0; startupHrs];
vAll = [u0; u0];

for i = 1:nU
    % reduce xmv8 amplitudes (unstable valve)
    if i == 8
        mlocal = [1 1.01 1 1 1 0.99 1 1 1 0.99 1 1 1 1.01 1];
    elseif i ==9
        mlocal = [1 1.01 1 1 1 0.995 1 1 1 0.995 1 1 1 1.01 1];
    elseif i == 10
        mlocal = [1 1 1 1 1 1 1 1 1 1 1 1 1 1 1];
    else
        mlocal = mult;
    end
    tShift = tLocal + startupHrs + (i-1)*segHrs;
    tAll   = [tAll; tShift(:)];
    block  = repmat(u0, numel(mlocal), 1);
    block(:,i) = u0(i)*mlocal(:);
    vAll   = [vAll; block];
end

[tAll, ia] = unique(tAll,'stable');
vAll = vAll(ia,:);

% -------------------------------------------------------------------------
% Create timeseries per XMV and store to workspace
% -------------------------------------------------------------------------
spTable = table(tAll);   % table to collect setpoints for saving
for i = 1:nU
    vals = vAll(:,i);
    sameIdx = abs(vals - u0(i)) < 1e-12;
    vals(sameIdx) = -1;                 % mark nominal periods
    mask = vals >= 0;
    vals(mask) = min(max(vals(mask),0),100);
    ts = timeseries(vals,tAll);
    assignin('base',sprintf('xmv%d_setpoint',i),ts);
    spTable.(sprintf('XMV%d_SP',i)) = vals;
end

assignin('base','dist',zeros(1,28));
assignin('base','Ts_base',0.0005);
assignin('base','Ts_save',1/60);

% -------------------------------------------------------------------------
% Run simulation safely
% -------------------------------------------------------------------------
set_param(modelName,'SaveTime','off','SaveOutput','on','SaveFormat','Array');

simFailed = false;
try
    simOut = sim(modelName,'StopTime',num2str(totalH));
catch ME
    warning('Simulation stopped early: %s',ME.message);
    simFailed = true;
end

% -------------------------------------------------------------------------
% Extract available results
% -------------------------------------------------------------------------
if exist('simOut','var')
    try tout = simOut.tout; catch; tout = []; end
    try simout = simOut.get('simout'); catch; simout = []; end
    try xmv = simOut.get('xmv'); catch; xmv = []; end
    try OpCost = simOut.get('OpCost'); catch; OpCost = []; end
else
    warning('No simOut variable recovered.');
    tout = []; simout = []; xmv = []; OpCost = [];
end

% -------------------------------------------------------------------------
% Auto‑increment save names
% -------------------------------------------------------------------------
if ~exist('results','dir'); mkdir('results'); end
baseName = fullfile('results',[mode '_sequential_customPattern']);
idx = 1;
while true
    runFile = sprintf('%s_%02d.csv',baseName,idx);
    setpFile = sprintf('%s_%02d_setpoints.csv',baseName,idx);
    if ~exist(runFile,'file') && ~exist(setpFile,'file')
        break;
    end
    idx = idx + 1;
end

% -------------------------------------------------------------------------
% Save setpoints always
% -------------------------------------------------------------------------
writetable(spTable,setpFile);
fprintf('Setpoints saved to %s\n',setpFile);

% -------------------------------------------------------------------------
% Save simulation results (even partial)
% -------------------------------------------------------------------------
if ~isempty(tout)
    data = [tout simout xmv OpCost];
    [~, nY] = size(simout);
    headers = ['Time_h', ...
        arrayfun(@(i)sprintf('XMEAS_%d',i),1:nY,'UniformOutput',false), ...
        arrayfun(@(i)sprintf('XMV_%d',i),1:nU,'UniformOutput',false), ...
        {'OpCost'}];
    writetable(array2table(data,'VariableNames',headers),runFile);
    fprintf('Simulation results saved to %s\n',runFile);
else
    warning('No time data captured—results file skipped.');
end

% -------------------------------------------------------------------------
% Quick verification plot
% -------------------------------------------------------------------------
if exist('xmv','var') && ~isempty(xmv)
    figure;
    plot(tout*60,xmv(:,1:12),'LineWidth',1.2);
    xlabel('Time [min]');
    ylabel('Valve (%)');
    title('Sequential custom-pattern test');
    legend(arrayfun(@(k)sprintf('XMV%d',k),1:12,'UniformOutput',false));
    grid on;
end