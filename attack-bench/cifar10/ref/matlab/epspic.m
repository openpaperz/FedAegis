% Define the X-axis data.
x = [0.00007943 , 0.00010000 , 0.00012589 , 0.00015849 , 0.00019953 , 0.00025119 , 0.00031623 , 0.00039811 , 0.00050119 , 0.00063096 , 0.00079433 , 0.00100000 , 0.00125893 , 0.00158489 , 0.00199526 , 0.00251189];

% Define the Y-axis data.
train_loss = [2.431, 1.909, 1.447, 1.186,0.9797,0.8337,0.7189,0.6512,0.6046,0.5778,0.5591,0.5599,0.5621,0.5695,0.5796,0.5879];
test_acc = [63.49,66.34,68.85,70.40,72.49,75.13,78.49,80.42,82.85,84.14,85.36,85.83,86.34,86.55,86.77,86.78];
test_acc = test_acc/100;
% Create a new figure.
figure;


yyaxis left;
plot(x, train_loss, '-.','DisplayName', 'Training Loss');
ylabel('Training Loss');
ylim([0.4, 2.4]); % Adjust the Y-axis limits.
yticks(0.4:0.4:2.4);

% Add the title and X-axis label.
xlabel('\bf{$\epsilon_G$}', 'Interpreter', 'latex');

% Create a second Y-axis for the test_acc line, placing the ticks on the left.
yyaxis right;
plot(x, test_acc, 'DisplayName', 'Test Accuracy');
ylabel('Test Accuracy');
ylim([0.6, 0.9]); % Adjust the Y-axis limits.


set(gca, 'XScale', 'log');
% Add the legend.
legend('Location', 'east', 'FontWeight', 'bold');
set(gca, 'FontSize', 14, 'Fontname', 'Times New Roman', 'FontWeight', 'bold');
% Display the grid.
grid on;

% Display the figure.
exportgraphics(gcf, './image/epsilon_diff.pdf', 'ContentType', 'vector', 'BackgroundColor', 'none');