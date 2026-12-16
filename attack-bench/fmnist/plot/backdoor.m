% Create the data matrix.


data = [75.53,76.05,76.24,77.96;
0.1126,0.087,0.05211,0.7398;
0.8838,0.9109,0.9466,0.006667;];
data(1, :) = data(1, :) / 100;
data(3, :) = 1 - data(3, :);

% Create legend labels.
legendLabels = {'FedAvg','UDP-FL', 'Multi-Krum','FedAegis' };

% colors = [222 82 83; 174 199 232; 255 187 120; 152 223 138]; % Red, green, and blue, respectively.
colors = [
0  114  189;
237  177   32;
119  172   48;
217   83   25;];
colors = colors/255;

% Create the bar chart.
h = bar(data);

for i = 1:numel(h)
    h(i).FaceColor = colors(i, :);
end

% Configure the legend.
legend(legendLabels, 'FontWeight','bold','Location','northwest', 'NumColumns', 2);%Location=[0.75,0.75,0.1,0.1]
%legend(legendLabels, 'Interpreter', 'latex','FontSize',10,'FontWeight','bold','Location','best');
xticklabels({'C-Acc', 'R-Acc', '1 - ASR'});
% Set the X-axis ticks and labels.
set(gca, 'FontSize', 24, 'XTick', 1:3, 'FontName', 'Times New Roman', 'FontWeight', 'bold');

% Set the Y-axis tick range and spacing.
ylim([0 1.11]); % Adjust the limits as needed.
yticks(0:0.2:1); % Adjust the tick spacing as needed.

% Add the title and labels.

ylabel('Accuracy and Performance', 'FontName', 'Times New Roman');

% Display the figure.
grid off;
exportgraphics(gca, './image/fmnist_backdoor.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');

%%
% Create the data matrix.
% data = [0.8326,0.8209,0.8397,0.8543;
%        0.8478,0.8552,0.8588,0.0360;
%         0.1502,0.1420,0.1395,0.8401;];

% data = data'; % Transpose the data matrix.

% % Create legend labels.
% legendLabels = {'C-Acc', 'ASR', 'R-Acc'};

% colors = [152 223 138;222 82 83;255 187 120]; % Red, green, and blue, respectively.
% colors = colors/255;
% % Create the bar chart.
% h = bar(data);

% for i = 1:numel(h)
%     h(i).FaceColor = colors(i, :);
% end

% % Configure the legend.
% legend(legendLabels, 'FontName', 'Times New Roman','FontSize',10,'FontWeight','bold',Location=[0.74,0.78,0.1,0.1]);%Location=[0.75,0.75,0.1,0.1]
% %legend(legendLabels, 'Interpreter', 'latex','FontSize',10,'FontWeight','bold','Location','best');
% xticklabels({'FedAvg','UDP-FL', 'Multi-Krum','FedAegis' });
% % Set the X-axis ticks and labels.
% set(gca, 'FontSize', 13,  'XTick', 1:4, 'FontName', 'Times New Roman');

% % Set the Y-axis tick range and spacing.
% ylim([0 1.11]); % Adjust the limits as needed.
% yticks(0:0.2:1); % Adjust the tick spacing as needed.

% % Add the title and labels.

% % ylabel('Recall (%)', 'FontName', 'Times New Roman');

% % Display the figure.
% grid off;
% exportgraphics(gca, './image/backdoor.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');
