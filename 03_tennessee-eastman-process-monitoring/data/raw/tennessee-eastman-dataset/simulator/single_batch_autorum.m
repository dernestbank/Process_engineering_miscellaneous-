%% --- Dynamic simulation, one variable changes ±10% per step, no plant stop ---
mode = 'mode1';
modelName = ['MultiLoop_' mode];
stopTimeHours = 0.5;          % total simulated time
changeIntervalMin = 5;     % setpoint update interval (min)
saveIntervalSec = 60;       % logging every minute

load('Mode1xInitial.mat');  % must contain all *_0, r*_0, SP17_0, etc.
load_system(modelName);
set_param(modelName,'StopFcn','');

% --- Base manipulated variables (steady state) ---
u0 = [63.053 53.98 24.644 61.302 22.21 40.064 38.10 ...
      46.534 47.446 41.106 18.114 50];

%% --- create time-varying setpoints: one variable changes ±10% each step ---
tfinal = stopTimeHours*3600;
tsteps = 0:(changeIntervalMin*60):tfinal;
nSteps = numel(tsteps);
nU = numel(u0);
uProfile = repmat(u0,nSteps,1);

for k = 2:nSteps
    idx = randi(nU);                 % random variable
    factor = 0.7 + 0.6*rand;         % ±30% jump
    uNew = uProfile(k-1,idx)*factor;
    uProfile(k,idx) = min(max(uNew,0),100);  % clamp 0–100
    uProfile(k,setdiff(1:nU,idx)) = uProfile(k-1,setdiff(1:nU,idx));
end

for i = 1:nU
    assignin('base', sprintf('xmv%d_setpoint', i), ...
        timeseries(uProfile(:,i), tsteps));
end

assignin('base','dist',zeros(1,28));
assignin('base','Ts_base',5/1000);
assignin('base','Ts_save',saveIntervalSec);

%% --- optional: ignore safety trips by flag inside TE Code ---
% If the TE Code.m (or S-function) recognizes ignoreTrips, it will bypass shutdown
assignin('base','ignoreTrips',true);

%% --- save setpoint schedule ---
if ~exist('results','dir'); mkdir('results'); end
header_u = arrayfun(@(i) sprintf('XMV%d_SP',i),1:nU,'UniformOutput',false);
Tsp = array2table([tsteps' uProfile],'VariableNames',['Time_s' header_u]);
writetable(Tsp, fullfile('results',[mode '_setpoints_onevar_10pct.csv']));

%% --- configure efficient logging (avoid duplicate tout) ---
set_param(modelName, ...
    'SaveTime','off', ...
    'SaveOutput','on', ...
    'SaveFormat','Array', ...
    'ReturnWorkspaceOutputs','off');

%% --- run simulation ---
% warning('off','Simulink:blocks:VariableTransportDelayBufferGrowing');
% simOut = sim(modelName, ...
%     'StopTime',num2str(tfinal), ...
%     'SaveOutput','on','SaveFormat','Array');

%% --- collect outputs ---
% tout = simOut.tout;
% simout = simOut.get('simout');
% xmv = simOut.get('xmv');
% OpCost = simOut.get('OpCost');
% 
% data = [tout simout xmv OpCost];
% [~, nY] = size(simout);
% headers = ['Time_s', ...
%     arrayfun(@(i)sprintf('XMEAS_%d',i),1:nY,'UniformOutput',false), ...
%     arrayfun(@(i)sprintf('XMV_%d',i),1:nU,'UniformOutput',false), ...
%     {'OpCost'}];
% 
% T = array2table(data,'VariableNames',headers);
% writetable(T, fullfile('results',[mode '_dynamic_run_onevar_10pct.csv']));
% 
% %close_system(modelName,0);