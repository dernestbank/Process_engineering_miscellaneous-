% Base case initialization

clear all; clc;
load Mode1xInitialxCustomSP


% modelName='MultiLoop_mode1_custom_sp';
% load_system(modelName);

% stopTimeHours = 50;          % total simulated time
% changeIntervalMin = 1;     % setpoint update interval (min)
saveIntervalSec = 60;       % logging every minute

% Open your model
modelName = 'RT_MultiLoop_mode1_custom_sp';
open_system(modelName);

% Set the fixed-step size
set_param(modelName, 'FixedStep', 'auto'); % Ensure this is compatible with all sample times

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
% dist = zeros(1,28);
for i=1:12;
    iChar=int2str(i);
    eval(['xmv',iChar,'_0=u0(',iChar,');']);
end

Fp_0=100;

% From table 1 (original paper), mass flow in kg h-1 / total flow in kg h-1
% so we have the rate
r1_0=0.251/Fp_0;
r2_0=3664/Fp_0; % D feed flow
r3_0=4509/Fp_0; % E feed flow
r4_0=9.35/Fp_0;
r5_0=0.337/Fp_0;
r6_0=25.16/Fp_0;
r7_0=22.95/Fp_0;

Eadj_0=0;
SP17_0=80.1;

% Note:  The values of xmv_0 and r_0 specified above get overridden
%        by the initial conditions specified in the xInitial variable,
%        loaded in the following statement.  The above statements are
%        only needed when starting from a new condition where xInitial
%        doesn't apply.
InitialyA = 100*32/(32+18.8);
InitialyAC = 32+18.8;

% Production, Strip Level, Sep Level, Reactor Level, Reactor Press, G mole%
% yA, yAC, Reactor Temp, Recycle Valve, Steam Valve, Agitator Setting
InitialSetPoints = [22.89  50 50 65 2800 53.8 InitialyA  InitialyAC 122.9 0 0 100];


% --- setpoint sequence: single-variable step and recovery cycles ---
stopTimeHours   = 500;     % total simulated time
changeIntervalH = 4;      % each step/recovery cycle duration (hours)
waitDurationH   = 2;    % time variable stays perturbed before reverting
nSP              = numel(InitialSetPoints);

tfinal = stopTimeHours;
stepDur = changeIntervalH;
waitDur = waitDurationH;

% time schedule for perturbation starts
tsteps = 0:stepDur:tfinal;
nSteps = numel(tsteps);

% initialize with nominal steady-state values
t = 0;
M = InitialSetPoints;


for k = 2:nSteps
    idx = randi(nSP);                         % random SP index
    perturbed = InitialSetPoints;              % start from base

    baseVal = InitialSetPoints(idx);

    if idx == 10 || idx == 11
        % --- discrete actuator (valve) ---
        perturbed(idx) = 1 - baseVal;          % toggle 0↔1
    elseif idx == 9
        % --- reactor temperature (limited ±5%) ---
        factor = 1 + 0.1*rand - 0.05;                  % uniform in [0.95, 1.05]
        perturbed(idx) = max(0, factor*baseVal);
    else
        % --- continuous variable ---
        factor = 1 + 0.2*rand - 0.1;                   % uniform in [0.9, 1.1]
        perturbed(idx) = max(0, factor*baseVal);
    end

    % Add intervals: start, hold, revert
    t = [t; tsteps(k)];
    M = [M; perturbed];

    t = [t; tsteps(k)+waitDur];
    M = [M; perturbed];

    t = [t; tsteps(k)+waitDur+1];
    M = [M; InitialSetPoints];
end
% trim any time points beyond final horizon
mask = t <= tfinal;
setpoints = timeseries(M(mask,:), t(mask));

assignin('base','setpoints', setpoints);





set_param(modelName,'StopFcn','');
tfinal = stopTimeHours;

assignin('base','dist',zeros(1,28));
assignin('base','Ts_base',5/10000);
assignin('base','Ts_save',1/60);


prod_sp = timeseries([22.89 24], [0 1]);
assignin('base', 'prod_sp', prod_sp);


%% --- configure efficient logging (avoid duplicate tout) ---
set_param(modelName, ...
    'SaveTime','off', ...
    'SaveOutput','on', ...
    'SaveFormat','Array', ...
    'ReturnWorkspaceOutputs','off');

%% --- run simulation ---
warning('off','Simulink:blocks:VariableTransportDelayBufferGrowing');
% simOut = sim(modelName, ...
%     'StopTime',num2str(tfinal), ...
%     'SaveOutput','on','SaveFormat','Array');
% 
% 
% % --- extract outputs ---
% tout = simOut.tout;
% simout = simOut.get('simout');
% xmv = simOut.get('xmv');
% OpCost = simOut.get('OpCost');
% mode='1';
% 
% [~, nY] = size(simout);
% [~, nU] = size(xmv);
% 
% % --- resample setpoints to have same time base ---
% sp_mat = squeeze(interp1(setpoints.Time, setpoints.Data, tout, 'previous', 'extrap'));
% 
% % if interp1 returns vector for single signal, enforce dimensions
% if isvector(sp_mat)
%     sp_mat = sp_mat(:);
% end
% 
% [~, nSP] = size(sp_mat);
% 
% % --- assemble matrix for saving ---
% data = [tout simout xmv OpCost sp_mat];
% 
% % --- headers ---
% headers = ['Time_s', ...
%     arrayfun(@(i)sprintf('XMEAS_%d',i),1:nY,'UniformOutput',false), ...
%     arrayfun(@(i)sprintf('XMV_%d',i),1:nU,'UniformOutput',false), ...
%     {'OpCost'}, ...
%     arrayfun(@(i)sprintf('SP_%d',i),1:nSP,'UniformOutput',false)];
% 
% % --- convert to table ---
% T = array2table(data,'VariableNames',headers);
% 
% % --- folder and filename logic ---
% if ~exist('results','dir')
%     mkdir('results');
% end
% 
% batchIdx = 1;
% baseName = sprintf('%s_dynamic_run_randSP_%dh_%dh', ...
%                    mode, stopTimeHours, changeIntervalH);
% fileName = fullfile('results', sprintf('%s_batch%d.csv', baseName, batchIdx));
% 
% while exist(fileName,'file')
%     batchIdx = batchIdx + 1;
%     fileName = fullfile('results', sprintf('%s_batch%d.csv', baseName, batchIdx));
% end
% 
% % --- save ---
% writetable(T, fileName);