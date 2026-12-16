% Create the data matrix.
data = [0.8326,0.8209,0.8397,0.8501;
    0.8478,0.8552,0.8588,0.0337;
0.1502,0.1420,0.1395,0.8384;];



% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','BIT-FL' };

colors = [222 82 83;174 199 232;255 187 120; 152 223 138]; % Red, green, and blue, respectively.
colors = colors/255;
% Create the bar chart.
h = bar(data);

for i = 1:numel(h)
    h(i).FaceColor = colors(i, :);
end

% Configure the legend.
legend(legendLabels, 'Interpreter', 'latex','FontSize',10,'FontWeight','bold',Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]
%legend(legendLabels, 'Interpreter', 'latex','FontSize',10,'FontWeight','bold','Location','best');
xticklabels({'C-Acc', 'ASR', 'R-Acc'});
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 13,  'XTick', 1:3, 'FontName', 'Times New Roman');

% Set the Y-axis tick range and spacing.
ylim([0 1.11]); % Adjust the limits as needed.
yticks(0:0.2:1); % Adjust the tick spacing as needed.

% Add the title and labels.

% ylabel('Recall (%)', 'FontName', 'Times New Roman');

% Display the figure.
grid off;
exportgraphics(gca, './image/backdoor.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');

%%
% Create the data matrix.
data = [0.8326,0.8209,0.8397,0.8543;
       0.8478,0.8552,0.8588,0.0360;
        0.1502,0.1420,0.1395,0.8401;];

data = data';

% Create legend labels.
legendLabels = {'C-Acc', 'ASR', 'R-Acc'};

colors = [152 223 138;222 82 83;255 187 120]; % Red, green, and blue, respectively.
colors = colors/255;
% Create the bar chart.
h = bar(data);

for i = 1:numel(h)
    h(i).FaceColor = colors(i, :);
end

% Configure the legend.
legend(legendLabels, 'FontName', 'Times New Roman','FontSize',10,'FontWeight','bold',Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]
%legend(legendLabels, 'Interpreter', 'latex','FontSize',10,'FontWeight','bold','Location','best');
xticklabels({'FedAvg','UDP-FL', 'Multi-Krum','BIT-FL' });
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 13,  'XTick', 1:4, 'FontName', 'Times New Roman');

% Set the Y-axis tick range and spacing.
ylim([0 1.11]); % Adjust the limits as needed.
yticks(0:0.2:1); % Adjust the tick spacing as needed.

% Add the title and labels.

% ylabel('Recall (%)', 'FontName', 'Times New Roman');

% Display the figure.
grid off;
exportgraphics(gca, './image/backdoor.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');